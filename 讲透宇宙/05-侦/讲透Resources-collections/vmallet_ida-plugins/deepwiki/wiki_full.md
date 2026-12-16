# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data.js](data.js)
- [index.html](index.html)

</details>



## Purpose and Scope

The ida-plugins repository is an interactive catalog system for IDA Pro plugins that provides dual presentation interfaces: a dynamic, searchable web application and a static documentation format. The system manages metadata for 618 plugins with features including filtering, sorting, statistics, and community-driven maintenance through GitHub workflows.

This document covers the overall system architecture, data flow, and component relationships. For detailed information about the plugin data structure and schema, see [Plugin Data Structure](#2.1). For build tool specifics, see [Build and Processing Tools](#4).

## System Architecture

The system implements a **dual-interface architecture** where a single data source (`tabledata`) serves both interactive and static presentation needs.

### Core Components Architecture

```mermaid
graph TB
    subgraph "Data Layer"
        tabledata["tabledata<br/>(data.js:1)"]
    end
    
    subgraph "Interactive Frontend"
        indexhtml["index.html"]
        mainjs["main.js"]
        tabulator["Tabulator Library"]
    end
    
    subgraph "Static Documentation"
        readmemd["README.md"]
        template["README-template.md"]
    end
    
    subgraph "Build Tools"
        jsstore["jsstore.py"]
        genreadme["gen_readme.py"]
        readmetojs["readme_to_js.py"]
    end
    
    tabledata --> mainjs
    tabledata --> genreadme
    template --> genreadme
    genreadme --> readmemd
    readmemd --> readmetojs
    readmetojs --> tabledata
    
    indexhtml --> mainjs
    mainjs --> tabulator
    jsstore --> genreadme
    jsstore --> readmetojs
```

**Data Flow and Processing Pipeline**

The system processes plugin information through multiple transformation stages, enabling bidirectional conversion between JavaScript and Markdown formats.

```mermaid
flowchart LR
    subgraph "Input"
        community["Community<br/>Contributions"]
        manual["Manual<br/>Updates"]
    end
    
    subgraph "Core Data"
        tabledata_var["tabledata variable<br/>(data.js:1)"]
    end
    
    subgraph "Processing"
        jsstore_load["jsstore.load()<br/>(jsstore.py)"]
        template_engine["Template Processing<br/>(gen_readme.py)"]
        markdown_parser["Markdown Parser<br/>(readme_to_js.py)"]
    end
    
    subgraph "Output Interfaces"
        web_app["Interactive Web App<br/>(index.html + main.js)"]
        static_doc["Static Documentation<br/>(README.md)"]
    end
    
    community --> tabledata_var
    manual --> tabledata_var
    tabledata_var --> jsstore_load
    jsstore_load --> template_engine
    template_engine --> static_doc
    static_doc --> markdown_parser
    markdown_parser --> tabledata_var
    tabledata_var --> web_app
```

Sources: [data.js:1-1700](), [index.html:1-201](), [main.js](), [gen_readme.py](), [readme_to_js.py](), [jsstore.py]()

## Data Management System

The system centers around a JavaScript array called `tabledata` that contains plugin metadata objects. Each plugin entry includes properties for name, URL, source language, categories, last update date, IDA version compatibility, and description.

```mermaid
graph TB
    subgraph "Data Storage"
        tabledata_array["tabledata[]<br/>(data.js:1)"]
    end
    
    subgraph "Data Processing"
        jsstore_class["jsstore.py<br/>load()/save() methods"]
        demjson_lib["demjson library<br/>JS parsing"]
    end
    
    subgraph "Data Validation"
        schema_validation["Plugin Schema<br/>Validation"]
        metadata_checks["Metadata<br/>Consistency"]
    end
    
    tabledata_array --> jsstore_class
    jsstore_class --> demjson_lib
    jsstore_class --> schema_validation
    schema_validation --> metadata_checks
```

The `jsstore.py` utility provides the bridge between JavaScript and Python environments, enabling automated processing while maintaining data integrity. It uses the `demjson` library for robust JavaScript object parsing.

Sources: [data.js:1-1700](), [jsstore.py]()

## User Interface Layer

### Interactive Web Application

The frontend uses the Tabulator library to provide advanced table functionality including real-time filtering, sorting, and statistics calculation.

```mermaid
graph TB
    subgraph "UI Components"
        filter_controls["Filter Controls<br/>(index.html:98-177)"]
        stats_display["Statistics Display<br/>(index.html:180-188)"]
        plugin_table["Plugin Table<br/>(index.html:190)"]
    end
    
    subgraph "JavaScript Logic"
        main_js["main.js<br/>Application Logic"]
        tabulator_init["Tabulator Initialization"]
        event_handlers["Event Handlers"]
    end
    
    subgraph "External Libraries"
        tabulator_lib["tabulator.min.js"]
        jquery_lib["jquery-3.6.0.slim.min.js"]
        moment_lib["moment.min.js"]
    end
    
    filter_controls --> main_js
    stats_display --> main_js
    plugin_table --> tabulator_init
    main_js --> tabulator_lib
    main_js --> jquery_lib
    main_js --> moment_lib
    tabulator_init --> event_handlers
```

The system supports category-based filtering (debug, decomp, deobf, dev, int, loader, proc, trace, ui) and source language filtering (C++, Python) through checkbox controls.

Sources: [index.html:98-177](), [index.html:180-188](), [main.js]()

### Static Documentation Generation

The static documentation system uses a template-based approach to generate the final `README.md` from plugin data.

```mermaid
graph LR
    subgraph "Template System"
        readme_template["README-template.md"]
        placeholder_markers["Placeholder Markers"]
    end
    
    subgraph "Generation Process"
        gen_readme_script["gen_readme.py"]
        data_injection["Data Injection"]
        markdown_output["Markdown Output"]
    end
    
    readme_template --> gen_readme_script
    placeholder_markers --> data_injection
    gen_readme_script --> data_injection
    data_injection --> markdown_output
    markdown_output --> README_md["README.md<br/>(lines 14-1700)"]
```

The generation process maintains the dual-interface paradigm by ensuring both presentation methods display identical plugin information with appropriate formatting for each medium.

Sources: [README.md:1-1700](), [README-template.md](), [gen_readme.py]()

## Build and Deployment Pipeline

The system supports GitHub Pages deployment and includes automated workflows for maintaining consistency between data formats.

### Bidirectional Format Conversion

```mermaid
graph TB
    subgraph "JavaScript Format"
        js_tabledata["tabledata array<br/>(data.js)"]
    end
    
    subgraph "Markdown Format"
        md_plugin_list["Plugin List<br/>(README.md)"]
    end
    
    subgraph "Conversion Tools"
        js_to_md["gen_readme.py<br/>JS → Markdown"]
        md_to_js["readme_to_js.py<br/>Markdown → JS"]
        jsstore_bridge["jsstore.py<br/>Format Bridge"]
    end
    
    js_tabledata --> js_to_md
    js_to_md --> md_plugin_list
    md_plugin_list --> md_to_js
    md_to_js --> js_tabledata
    jsstore_bridge --> js_to_md
    jsstore_bridge --> md_to_js
```

This bidirectional capability enables flexible maintenance workflows where updates can be made in either format and synchronized to the other.

Sources: [gen_readme.py](), [readme_to_js.py](), [jsstore.py]()

## External Dependencies and Integration

The system integrates several external libraries and services:

- **Tabulator**: Interactive table functionality with sorting, filtering, and pagination
- **jQuery**: DOM manipulation and event handling
- **Moment.js**: Date formatting and manipulation
- **GitHub Pages**: Static hosting for the interactive interface
- **GitHub API**: Community contribution workflow through pull requests

The CSS theming system includes support for both light and dark modes using `prefers-color-scheme` media queries, with custom overrides for the midnight theme.

Sources: [index.html:6-8](), [index.html:68-80](), [index.html:192-196]()

---

# Page: Core Data System

# Core Data System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data.js](data.js)
- [tools/jsstore.py](tools/jsstore.py)

</details>



The Core Data System forms the foundational layer of the ida-plugins repository, managing the central catalog of IDA Pro plugin metadata. This system provides a single source of truth for all plugin information, supporting both the interactive web interface and static documentation generation through a JavaScript-based data structure and accompanying Python utilities.

For information about the interactive web interface that consumes this data, see [Interactive Web Interface](#3.1). For details about static documentation generation, see [Static Documentation](#3.2).

## Plugin Data Structure

The core data is stored in `data.js` as a JavaScript array named `tabledata`, containing metadata for over 600 IDA Pro plugins. Each plugin entry follows a consistent schema with the following attributes:

| Attribute | Key | Type | Description | Example |
|-----------|-----|------|-------------|---------|
| Plugin Name | `name` | String | Display name of the plugin | "FindCrypt2" |
| Repository URL | `url` | String | Link to source repository | "https://github.com/..." |
| Source Language | `src` | String | Implementation language | "py", "c++", "c#" |
| Categories | `cats` | String | Comma-separated categories | "decomp, debug" |
| Last Update | `last` | String | Date in YYYYMMDD format | "20241115" |
| IDA Version | `vers` | String | Compatible IDA version | "7.7", "8.0" |
| Description | `desc` | String | Plugin functionality description | "Search for crypto constants" |

### Data Schema Diagram

```mermaid
erDiagram
    tabledata {
        string name "Plugin display name"
        string url "Repository URL"
        string src "Source language"
        string cats "Categories (comma-separated)"
        string last "Last update (YYYYMMDD)"
        string vers "IDA version compatibility"
        string desc "Functionality description"
    }
```

**Sources:** [data.js:1-2571](), [tools/jsstore.py:14-26]()

## Data Management Infrastructure

The `jsstore.py` module provides the core utilities for loading, validating, and processing plugin data between JavaScript and Python formats. This bridge enables the build tools to work with the data programmatically.

### Core Components

#### Plugin Loading and Parsing

The `load_plugins()` function extracts the JavaScript array structure from `data.js`:

- Uses regex pattern `JS_VAR` to match the variable declaration
- Parses JSON content using the `demjson` library 
- Returns a list of dictionaries representing plugin entries
- Supports optional attribute validation

#### Data Validation System

The validation system ensures data integrity across the catalog:

- `VALID_ATTRS` constant defines allowed attribute names
- `check_attrs()` function validates plugin entries against the schema
- Raises exceptions for unknown or invalid attributes

#### Entry Formatting

The `EntryFormatter` class provides consistent output formatting:

- Handles attribute escaping for special characters
- Maintains canonical ordering of plugin attributes
- Supports output to different file streams

### Data Processing Flow

```mermaid
flowchart TD
    A["data.js"] --> B["load_plugins()"]
    B --> C["demjson.decode()"]
    C --> D["Plugin List<br/>(Python dicts)"]
    D --> E["check_attrs()"]
    E --> F["Validated Data"]
    F --> G["EntryFormatter"]
    G --> H["print_plugins()"]
    H --> I["Canonical JS Output"]
    
    J["JS_VAR regex"] --> B
    K["VALID_ATTRS"] --> E
```

**Sources:** [tools/jsstore.py:66-94](), [tools/jsstore.py:57-64](), [tools/jsstore.py:30-55]()

## Storage Format and Organization

### JavaScript Variable Structure

The data is stored as a single JavaScript variable declaration in `data.js`:

```javascript
var tabledata = [
{name: "3DS-Code-Loader",
 url: "https://github.com/SinaMegapolis/3DS-Code-Loader",
 src: "c++",
 cats: "loader",
 last: "20220801",
 vers: "7.6",
 desc: "IDA Pro 7.6 Plugin to load ExeFS and CRO code..."},
// ... additional entries
];
```

### Canonical Ordering

Plugin entries are sorted using the `_info_key()` function which:
- Converts plugin names to lowercase
- Removes spaces, hyphens, and underscores
- Provides consistent alphabetical ordering

### Data Integrity Features

- **Escape Handling**: Special characters in descriptions are properly escaped
- **Encoding**: UTF-8 encoding ensures international character support  
- **Validation**: Attribute checking prevents malformed entries
- **Consistent Format**: All entries follow the same structure and ordering

**Sources:** [data.js:1-10](), [tools/jsstore.py:81-94](), [tools/jsstore.py:35-43]()

## Integration Architecture

The Core Data System serves as the central hub for multiple system components, enabling both static and dynamic plugin catalog functionality.

### System Integration Map

```mermaid
graph TB
    subgraph "Core Data Layer"
        DS["data.js<br/>tabledata array"]
        JSS["jsstore.py<br/>Data utilities"]
    end
    
    subgraph "Build Tools"
        GR["gen_readme.py<br/>Static generator"]
        RJS["readme_to_js.py<br/>Format converter"]
    end
    
    subgraph "User Interfaces"
        WEB["main.js<br/>Interactive table"]
        README["README.md<br/>Static documentation"]
    end
    
    subgraph "External Integration"
        GITHUB["GitHub Pages<br/>Hosting"]
        CONTRIB["Community<br/>Contributions"]
    end
    
    DS --> WEB
    DS --> JSS
    JSS --> GR
    JSS --> RJS
    GR --> README
    RJS --> DS
    WEB --> GITHUB
    README --> GITHUB
    CONTRIB --> DS
```

### Data Flow Patterns

The system supports bidirectional data flow:

1. **Forward Flow**: `data.js` → build tools → output formats
2. **Reverse Flow**: `README.md` → `readme_to_js.py` → `data.js` 
3. **Validation Loop**: Changes validated through `jsstore.py` utilities

### API Surface

The `jsstore.py` module exposes key functions for system integration:

- `load_plugins(js_file, check_attributes=False)`: Load and parse plugin data
- `print_plugins(plugins, file=sys.stdout)`: Output canonical format
- `check_attrs(plugins)`: Validate plugin attribute schema
- `EntryFormatter(attrs).emit(file)`: Format individual entries

**Sources:** [tools/jsstore.py:66-78](), [tools/jsstore.py:87-94](), [tools/jsstore.py:57-64](), [tools/jsstore.py:44-55]()

---

# Page: Plugin Data Structure

# Plugin Data Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data.js](data.js)

</details>



This document details the core data structure that powers the ida-plugins repository: the `tabledata` JavaScript array in `data.js`. This centralized schema defines how plugin metadata is stored, validated, and processed throughout the system.

For information about the data management utilities that work with this structure, see [Data Management Tools](#2.2). For details on how this data is presented to users, see [User Interfaces](#3).

## Overview and Purpose

The plugin data structure serves as the single source of truth for all IDA Pro plugin information in the repository. It consists of a JavaScript array containing structured metadata for each plugin, enabling both programmatic processing and human-readable presentation.

**Core Data Entity**: `tabledata` - JavaScript array containing plugin metadata objects
**Storage Location**: [data.js:1]()
**Current Scale**: 618+ plugin entries
**Primary Consumers**: Interactive web interface, README generation, format conversion tools

Sources: [data.js:1-4385]()

## Plugin Object Schema

Each plugin in the `tabledata` array follows a consistent object structure with both required and optional fields:

```mermaid
graph TD
    subgraph "Plugin Object Structure"
        A[name] --> B["Required: Plugin display name"]
        C[url] --> D["Required: Repository/download URL"]
        E[src] --> F["Required: Source language"]
        G[cats] --> H["Optional: Category classification"]
        I[last] --> J["Optional: Last update date (YYYYMMDD)"]
        K[vers] --> L["Optional: IDA Pro version"]
        M[desc] --> N["Required: Plugin description"]
    end
```

Sources: [data.js:2-8](), [data.js:10-15](), [data.js:17-22]()

### Required Fields

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `name` | String | Human-readable plugin name | `"3DS-Code-Loader"` |
| `url` | String | Repository or download URL | `"https://github.com/..."` |
| `src` | String | Source programming language | `"c++"`, `"py"`, `"idc"` |
| `desc` | String | Plugin functionality description | `"IDA Pro 7.6 Plugin to load..."` |

### Optional Fields

| Field | Type | Description | Format |
|-------|------|-------------|--------|
| `cats` | String | Comma-separated categories | `"loader"`, `"debug, int"` |
| `last` | String | Last update date | `"YYYYMMDD"` format |
| `vers` | String | Supported IDA Pro version | `"7.6"`, `"8.0"` |

Sources: [data.js:2-8](), [data.js:37-43](), [data.js:51-56]()

## Data Structure Patterns

### Basic Plugin Entry

```javascript
{name: "3DS-Code-Loader",
 url: "https://github.com/SinaMegapolis/3DS-Code-Loader",
 src: "c++",
 cats: "loader",
 last: "20220801",
 vers: "7.6",
 desc: "IDA Pro 7.6 Plugin to load ExeFS and CRO code from CXI files."}
```

### Minimal Plugin Entry

```javascript
{name: "Adobe Flash disassembler",
 url: "https://hex-rays.com/contests/2009/SWF/ReadMe.txt",
 src: "c++",
 cats: "loader, proc",
 desc: "The 2 plugins present in this archive will enable IDA to parse SWF files..."}
```

Sources: [data.js:2-8](), [data.js:45-49]()

## Category Classification System

The `cats` field uses a standardized vocabulary for plugin categorization:

```mermaid
graph LR
    subgraph "Plugin Categories"
        A["cats field"] --> B["loader"]
        A --> C["proc"]
        A --> D["debug"]
        A --> E["decomp"]
        A --> F["deobf"]
        A --> G["int"]
        A --> H["trace"]
        A --> I["collab"]
        A --> J["ui"]
        A --> K["dev"]
    end
    
    subgraph "Category Meanings"
        B --> B1["File format loaders"]
        C --> C1["Processor modules"]
        D --> D1["Debugging tools"]
        E --> E1["Decompilation aids"]
        F --> F1["Deobfuscation tools"]
        G --> G1["External integrations"]
        H --> H1["Execution tracing"]
        I --> I1["Collaboration tools"]
        J --> J1["UI enhancements"]
        K --> K1["Development tools"]
    end
```

Sources: [data.js:5](), [data.js:33](), [data.js:40](), [data.js:54]()

## Source Language Distribution

The `src` field categorizes plugins by implementation language:

| Language | Code | Example Plugins |
|----------|------|-----------------|
| Python | `"py"` | Most modern plugins |
| C++ | `"c++"` | Performance-critical plugins |
| IDC | `"idc"` | Legacy IDA scripts |
| Rust | `"rs"` | Modern systems plugins |
| C# | `"c#"` | Windows-specific tools |
| Go | `"go"` | Network/service tools |

Sources: [data.js:4](), [data.js:19](), [data.js:449](), [data.js:467]()

## Date Format and Versioning

### Last Update Dates

Dates follow the `YYYYMMDD` format for consistent sorting and comparison:

```javascript
last: "20220801"  // August 1, 2022
last: "20241118"  // November 18, 2024
```

### IDA Pro Version Compatibility

Version strings indicate minimum or target IDA Pro versions:

```javascript
vers: "7.6"   // IDA Pro 7.6
vers: "8.0"   // IDA Pro 8.0
vers: "6.95"  // IDA Pro 6.95
```

Sources: [data.js:6](), [data.js:7](), [data.js:42]()

## Data Validation Rules

### URL Validation Patterns

The system accepts various URL formats for plugin sources:

```mermaid
graph TD
    subgraph "Accepted URL Types"
        A["url field"] --> B["GitHub repositories"]
        A --> C["SourceForge projects"]
        A --> D["Direct download links"]
        A --> E["Documentation pages"]
        A --> F["Archive files"]
    end
    
    subgraph "URL Examples"
        B --> B1["github.com/user/repo"]
        C --> C1["sourceforge.net/projects/..."]
        D --> D1["hex-rays.com/contests/..."]
        E --> E1["blog posts, documentation"]
        F --> F1[".zip, .rar files"]
    end
```

Sources: [data.js:3](), [data.js:46](), [data.js:415]()

## Integration with Processing Pipeline

The `tabledata` structure is designed for efficient processing by multiple system components:

```mermaid
graph LR
    subgraph "Data Flow"
        A["tabledata array"] --> B["main.js"]
        A --> C["gen_readme.py"]
        A --> D["readme_to_js.py"]
        
        B --> E["Interactive table rendering"]
        C --> F["Static README generation"]
        D --> G["Format conversion"]
    end
    
    subgraph "Processing Requirements"
        H["Field validation"] --> A
        I["Category normalization"] --> A
        J["Date parsing"] --> A
        K["URL validation"] --> A
    end
```

Sources: [data.js:1]()

## Examples by Plugin Type

### Loader Plugin
```javascript
{name: "CGC Loader",
 url: "https://github.com/cseagle/cgc_ldr",
 src: "c++",
 cats: "loader",
 last: "20180409",
 vers: "7.0",
 desc: "IDA Loader for DARPA CGC binaries."}
```

### Decompilation Tool
```javascript
{name: "abyss",
 url: "https://github.com/patois/abyss",
 src: "py",
 cats: "decomp",
 last: "20221026",
 desc: "Postprocess Hexrays Decompiler Output"}
```

### Integration Plugin
```javascript
{name: "BAP IDA Python",
 url: "https://github.com/binaryanalysisplatform/bap-ida-python",
 src: "py",
 cats: "int",
 last: "20200212",
 vers: "7.3",
 desc: "Integrate BAP (Binary Analysis Platform) with IDA..."}
```

Sources: [data.js:393-399](), [data.js:30-35](), [data.js:220-226]()

---

# Page: Data Management Tools

# Data Management Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/jsstore.py](tools/jsstore.py)

</details>



## Purpose and Scope

The Data Management Tools provide utilities for loading, validating, and processing plugin data between JavaScript and Python formats. This system centers around the `jsstore.py` module, which serves as the primary bridge between the JavaScript-based plugin catalog and Python-based build tools.

This document covers the core data management utilities that enable bidirectional conversion between JavaScript plugin data and Python dictionaries. For information about the plugin data structure itself, see [Plugin Data Structure](#2.1). For information about how these tools integrate with documentation generation, see [README Generation](#4.1) and [Format Conversion](#4.2).

## Plugin Attribute Schema

The `jsstore.py` module defines a standardized schema for plugin metadata through a set of attribute constants that ensure consistency across all data operations.

### Core Attribute Definitions

| Attribute | Constant | Purpose |
|-----------|----------|---------|
| Plugin Name | `ATTR_NAME` | Primary identifier for the plugin |
| Repository URL | `ATTR_URL` | Link to plugin repository or download |
| Source Code | `ATTR_SRC` | Programming language or source type |
| Categories | `ATTR_CATS` | Functional classification tags |
| Last Updated | `ATTR_LAST` | Most recent modification date |
| Version | `ATTR_VERS` | Current version identifier |
| Description | `ATTR_DESC` | Human-readable plugin description |

The system enforces this schema through the `VALID_ATTRS` set [tools/jsstore.py:23-25]() and validation functions that reject unknown attributes.

### Attribute Validation Flow

```mermaid
flowchart TD
    A["load_plugins()"] --> B["demjson.decode()"]
    B --> C["check_attributes=True?"]
    C -->|Yes| D["check_attrs()"]
    C -->|No| E["Return plugins list"]
    D --> F["Validate against VALID_ATTRS"]
    F --> G["Unknown attrs found?"]
    G -->|Yes| H["Raise Exception"]
    G -->|No| E
    
    subgraph "Attribute Constants"
        I["ATTR_NAME<br/>ATTR_URL<br/>ATTR_SRC<br/>ATTR_CATS<br/>ATTR_LAST<br/>ATTR_VERS<br/>ATTR_DESC"]
    end
    
    F --> I
```

Sources: [tools/jsstore.py:14-25](), [tools/jsstore.py:57-63](), [tools/jsstore.py:66-78]()

## Data Loading Operations

The `load_plugins()` function provides the primary interface for extracting plugin data from JavaScript files and converting it into Python data structures.

### JavaScript Variable Parsing

The system uses a regular expression pattern to extract JavaScript variable assignments from plugin data files:

```mermaid
flowchart LR
    A["JavaScript File<br/>var tabledata = [...]"] --> B["JS_VAR regex<br/>^var [^=]*= *(.*);$"]
    B --> C["Extract JSON array"]
    C --> D["demjson.decode()"]
    D --> E["Python list of dicts"]
    
    subgraph "Error Handling"
        F["Match failed?<br/>Raise Exception"]
    end
    
    B --> F
```

The parsing process handles multi-line JavaScript variable definitions and extracts the JSON array portion for conversion [tools/jsstore.py:27](), [tools/jsstore.py:70-73]().

### Data Loading Interface

| Function | Parameters | Return Type | Purpose |
|----------|------------|-------------|---------|
| `load_plugins()` | `js_file: str`, `check_attributes: bool` | `List[Dict[str, str]]` | Parse JS file into plugin dictionaries |
| `check_attrs()` | `plugins: List[Dict]` | `None` | Validate plugin attributes against schema |

Sources: [tools/jsstore.py:66-78](), [tools/jsstore.py:57-63]()

## Data Validation and Processing

The validation system ensures data integrity by checking plugin entries against the defined attribute schema and providing detailed error reporting for invalid entries.

### Validation Process

```mermaid
flowchart TD
    A["Plugin Entry Dictionary"] --> B["Extract keys set"]
    B --> C["Check keys.issubset(VALID_ATTRS)"]
    C -->|Valid| D["Continue processing"]
    C -->|Invalid| E["Calculate unknown keys<br/>keys - VALID_ATTRS"]
    E --> F["Raise Exception with<br/>entry index and unknown keys"]
    
    subgraph "Error Details"
        G["Entry index: {i}"]
        H["Unknown attributes: {set}"]
    end
    
    F --> G
    F --> H
```

The validation function [tools/jsstore.py:57-63]() iterates through all plugin entries and identifies specific problematic attributes, providing precise error messages for debugging.

### Sorting and Normalization

The system provides a consistent sorting mechanism through the `_info_key()` function, which creates normalized sorting keys by:

1. Converting plugin names to lowercase
2. Removing spaces, hyphens, and underscores
3. Using the sanitized name as the sort key

This ensures consistent ordering across different output formats [tools/jsstore.py:81-84]().

Sources: [tools/jsstore.py:57-63](), [tools/jsstore.py:81-84]()

## Data Output and Formatting

The `EntryFormatter` class provides structured output generation for plugin data, ensuring consistent JavaScript variable formatting across the system.

### EntryFormatter Architecture

```mermaid
classDiagram
    class EntryFormatter {
        +attrs: dict
        +__init__(attrs)
        +emit(file)
        +_emit_attr_maybe(name, out_name, prefix, suffix, escape, end, file)
    }
    
    class OutputMethods {
        +emit() : Full entry output
        +_emit_attr_maybe() : Conditional attribute output
    }
    
    EntryFormatter --> OutputMethods
    
    note for EntryFormatter "Handles JavaScript formatting\nwith proper escaping"
    note for OutputMethods "Supports conditional output\nand string escaping"
```

### Attribute Output Formatting

The `_emit_attr_maybe()` method [tools/jsstore.py:35-42]() provides flexible attribute output with:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `name` | Source attribute name | Required |
| `out_name` | Output attribute name | Same as `name` |
| `prefix` | Leading whitespace/formatting | `""` |
| `suffix` | Trailing punctuation | `""` |
| `escape` | String escaping for newlines/quotes | `False` |
| `end` | Line ending character | `'\n'` |

### Plugin Output Generation

The `print_plugins()` function orchestrates the complete output process:

```mermaid
flowchart TD
    A["Input: plugins list"] --> B["Sort by _info_key()"]
    B --> C["Print var tabledata = ["]
    C --> D["For each plugin"]
    D --> E["EntryFormatter(info).emit()"]
    E --> F["Format all attributes"]
    F --> G["Print closing ];"]
    
    subgraph "EntryFormatter.emit()"
        H["Print opening {"]
        I["Emit name, url, src, cats, last, vers"]
        J["Emit desc with escaping"]
        K["Print closing },"]
    end
    
    E --> H
    H --> I
    I --> J
    J --> K
```

Sources: [tools/jsstore.py:30-55](), [tools/jsstore.py:87-93]()

## Integration with Build Pipeline

The `jsstore.py` module serves as the foundational data management layer that enables the bidirectional data flow between JavaScript and Python components in the build system.

### System Integration Points

```mermaid
flowchart LR
    subgraph "Data Sources"
        A["data.js<br/>tabledata variable"]
        B["Community contributions<br/>Manual updates"]
    end
    
    subgraph "jsstore.py Core"
        C["load_plugins()"]
        D["check_attrs()"]
        E["EntryFormatter"]
        F["print_plugins()"]
    end
    
    subgraph "Build Tools"
        G["gen_readme.py<br/>Documentation generation"]
        H["readme_to_js.py<br/>Format conversion"]
    end
    
    subgraph "Outputs"
        I["README.md<br/>Static documentation"]
        J["Updated data.js<br/>Processed plugin data"]
    end
    
    A --> C
    B --> A
    C --> D
    D --> E
    E --> F
    C --> G
    F --> H
    G --> I
    H --> J
    J --> A
```

### Build Tool Dependencies

The data management utilities provide essential services to downstream build processes:

| Tool | Dependency | Usage |
|------|------------|-------|
| `gen_readme.py` | `load_plugins()` | Extract plugin data for template processing |
| `readme_to_js.py` | `print_plugins()` | Output formatted JavaScript after conversion |
| Data validation | `check_attrs()` | Ensure data integrity during build processes |

The modular design allows each build tool to import and use specific functions from `jsstore.py` without requiring the full module interface, supporting maintainable and testable build processes.

Sources: [tools/jsstore.py:1-94]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.html](index.html)
- [main.js](main.js)

</details>



This document covers the dual presentation system that enables users to discover and explore the IDA Pro plugin catalog. The system provides both a static documentation interface and an interactive web interface, each serving different user needs and discovery patterns. For information about the underlying data structures that power these interfaces, see [Plugin Data Structure](#2.1). For details about the build tools that generate these interfaces, see [Build and Processing Tools](#4).

## Overview

The ida-plugins repository implements a sophisticated dual-interface architecture where users can access the same plugin catalog through two distinct presentation layers:

- **Static Documentation Interface**: Traditional README.md-based plugin listing embedded in the GitHub repository
- **Interactive Web Interface**: Dynamic GitHub Pages site with filtering, sorting, and real-time statistics

Both interfaces are generated from the same authoritative data source (`data.js`) but serve complementary user workflows and discovery patterns.

### User Interface Architecture

```mermaid
graph TB
    subgraph "Data Layer"
        DataJS["data.js<br/>tabledata array<br/>618 plugin records"]
    end
    
    subgraph "Static Interface"
        README["README.md<br/>Static plugin list<br/>GitHub repository view"]
        Template["README-template.md<br/>Documentation template"]
    end
    
    subgraph "Interactive Interface"  
        IndexHTML["index.html<br/>Web page structure"]
        MainJS["main.js<br/>Tabulator configuration<br/>Filter logic"]
        TabulatorLib["Tabulator library<br/>Interactive table widget"]
    end
    
    subgraph "User Access Points"
        GitHubRepo["GitHub Repository<br/>vmallet/ida-plugins"]
        GitHubPages["GitHub Pages<br/>vmallet.github.io/ida-plugins"]
    end
    
    DataJS --> README
    DataJS --> MainJS
    Template --> README
    IndexHTML --> MainJS
    MainJS --> TabulatorLib
    
    README --> GitHubRepo
    IndexHTML --> GitHubPages
    MainJS --> GitHubPages
    TabulatorLib --> GitHubPages
    
    GitHubRepo -.->|"[Go to interactive list]"| GitHubPages
```

**Interface Cross-Referencing**
```mermaid
journey
    title Plugin Discovery User Journey
    section Repository Discovery
      Browse GitHub repo: 5: User
      Read static README: 4: User
      Find interactive link: 5: User
    section Interactive Exploration
      Access GitHub Pages: 5: User, System
      Apply filters: 5: User
      Sort by criteria: 4: User
      View real-time stats: 3: User
    section Plugin Selection
      Click plugin link: 5: User
      Visit external repository: 3: User, External
```

Sources: [README.md:1-13](), [index.html:85-87](), [main.js:2-19]()

## Interface Components and Data Flow

The two interfaces share a common data foundation but implement different presentation strategies optimized for their respective contexts.

### Data Binding Architecture

```mermaid
graph LR
    subgraph "Core Data"
        TableData["tabledata variable<br/>JavaScript array<br/>Plugin metadata objects"]
    end
    
    subgraph "Static Generation"
        GenReadme["gen_readme.py<br/>Template processor"]
        ReadmeOutput["README.md<br/>Markdown list format"]
    end
    
    subgraph "Interactive Loading"
        MainJSLoad["main.js:3<br/>data:tabledata"]
        TabulatorTable["Tabulator instance<br/>Dynamic table rendering"]
        FilterSystem["customFilter function<br/>Real-time filtering"]
    end
    
    TableData --> GenReadme
    TableData --> MainJSLoad
    GenReadme --> ReadmeOutput
    MainJSLoad --> TabulatorTable
    TabulatorTable --> FilterSystem
```

**Interactive Interface Component Hierarchy**
```mermaid
graph TB
    subgraph "HTML Structure"
        IndexHTML["index.html"]
        PageTitle["h1.title<br/>'The Interactive IDA Plugin List'"]
        FiltersDiv["div.section<br/>Filter controls"]
        StatsDiv["div#stats<br/>Real-time statistics"]
        TableDiv["div#plugin-table<br/>Tabulator container"]
    end
    
    subgraph "JavaScript Layer"
        MainJS["main.js"]
        TabulatorConfig["Tabulator configuration<br/>columns, formatters"]
        FilterArrays["src[], cats[]<br/>Active filter values"]
        UpdateFunctions["updateFilter()<br/>updateStats()"]
    end
    
    subgraph "External Libraries"
        TabulatorJS["tabulator.min.js<br/>Table rendering engine"]
        MomentJS["moment.min.js<br/>Date formatting"]
        JQuery["jquery-3.6.0.slim.min.js<br/>DOM manipulation"]
    end
    
    IndexHTML --> MainJS
    FiltersDiv --> FilterArrays
    TableDiv --> TabulatorConfig
    StatsDiv --> UpdateFunctions
    
    MainJS --> TabulatorJS
    MainJS --> MomentJS
    MainJS --> JQuery
```

Sources: [index.html:84-190](), [main.js:2-19](), [main.js:20-34]()

## Interface Feature Comparison

| Feature | Static Interface | Interactive Interface |
|---------|-----------------|----------------------|
| **Data Source** | `README.md` generated from `tabledata` | Direct `tabledata` consumption |
| **Filtering** | Browser text search only | Multi-dimensional filters |
| **Sorting** | Fixed alphabetical order | Dynamic column sorting |
| **Statistics** | Fixed count display | Real-time filtered statistics |
| **Updates** | Requires repository rebuild | Instant client-side updates |
| **Accessibility** | Full GitHub integration | Standalone web application |

### Static Interface Structure

The static interface presents plugins as a structured Markdown list within the repository's README.md file:

```mermaid
graph TB
    subgraph "README.md Structure"
        Header["# Interactive IDA Plugin List<br/>Repository introduction"]
        InteractiveLink["**[Go to interactive list]**<br/>Cross-reference to GitHub Pages"]
        ContributeSection["## Contribute!<br/>Community guidelines"]
        PluginSection["## Plugins<br/>618 plugins"]
        PluginEntries["* [plugin-name](url): description<br/>_Updated: date &nbsp;&nbsp; Language: lang_"]
    end
    
    subgraph "Template System"
        ReadmeTemplate["README-template.md<br/>Static content template"]
        GenReadmePy["gen_readme.py<br/>Plugin list injection"]
    end
    
    ReadmeTemplate --> Header
    ReadmeTemplate --> InteractiveLink
    ReadmeTemplate --> ContributeSection
    GenReadmePy --> PluginSection
    GenReadmePy --> PluginEntries
```

Sources: [README.md:1-18](), [README.md:13-16]()

### Interactive Interface Components

The interactive interface implements a sophisticated filtering and display system using modern web technologies:

**Filter System Architecture**
```mermaid
graph TB
    subgraph "Filter Controls"
        SrcCheckboxes["src_checkboxes[]<br/>#src-cpp, #src-py"]
        CatsCheckboxes["cats_checkboxes[]<br/>#cats-collab, #cats-debug, etc."]
    end
    
    subgraph "Filter Logic"
        GetCheckedValues["getCheckedValues()<br/>Extract selected values"]
        CustomFilter["customFilter(data)<br/>Row filtering logic"]
        UpdateFilter["updateFilter()<br/>Apply filters to table"]
    end
    
    subgraph "Table Response"
        SetFilter["table.setFilter(customFilter)"]
        DataFiltered["table.on('dataFiltered')<br/>Update statistics"]
        TableRedraw["table.redraw()<br/>Refresh display"]
    end
    
    SrcCheckboxes --> GetCheckedValues
    CatsCheckboxes --> GetCheckedValues
    GetCheckedValues --> UpdateFilter
    UpdateFilter --> CustomFilter
    CustomFilter --> SetFilter
    SetFilter --> DataFiltered
    DataFiltered --> TableRedraw
```

**Statistics System**
```mermaid
graph LR
    subgraph "Data Processing"
        BuildStats["buildStats(rows)<br/>Count languages/categories"]
        DefaultDict["DefaultDict class<br/>Auto-initializing counters"]
    end
    
    subgraph "Statistics Display"
        PluginCount["#plugin-count<br/>Total filtered plugins"]
        StatsLanguages["#stats-languages<br/>Language breakdown"]
        StatsCategories["#stats-categories<br/>Category breakdown"]
    end
    
    subgraph "Update Triggers"
        DataFilteredEvent["table.on('dataFiltered')<br/>Filter change event"]
        UpdateStatsCall["updateStats(rows)<br/>Refresh statistics"]
    end
    
    BuildStats --> DefaultDict
    DataFilteredEvent --> UpdateStatsCall
    UpdateStatsCall --> BuildStats
    BuildStats --> PluginCount
    BuildStats --> StatsLanguages  
    BuildStats --> StatsCategories
```

Sources: [main.js:20-55](), [main.js:121-146](), [main.js:168-175](), [index.html:98-177]()

---

# Page: Interactive Web Interface

# Interactive Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.html](index.html)
- [main.js](main.js)

</details>



This document covers the GitHub Pages hosted interactive web interface that provides dynamic filtering, sorting, and exploration capabilities for the IDA Pro plugin catalog. The interface presents plugin data in a responsive table format with real-time statistics and user-controlled filters.

For information about the static README documentation system, see [Static Documentation](#3.2). For details about the underlying plugin data structure, see [Plugin Data Structure](#2.1).

## System Overview

The interactive web interface consists of an HTML page served via GitHub Pages that loads plugin data from `data.js` and renders it using the Tabulator library. Users can filter plugins by source language and category, sort by any column, and view real-time statistics about the filtered dataset.

**Core Architecture Diagram**
```mermaid
graph TB
    subgraph "HTML Structure"
        HTML["index.html"]
        TITLE["h1.title: Interactive IDA Plugin List"]
        FILTERS["Filter Section"]
        STATS["Statistics Display"]
        TABLE_CONTAINER["#plugin-table div"]
    end
    
    subgraph "JavaScript Components"
        MAIN_JS["main.js"]
        TABULATOR["Tabulator Instance"]
        FILTER_LOGIC["customFilter()"]
        STATS_LOGIC["updateStats()"]
        EVENT_HANDLERS["registerUpdate()"]
    end
    
    subgraph "Data Sources"
        DATA_JS["data.js: tabledata"]
        EXTERNAL_LIBS["Tabulator, jQuery, moment.js"]
    end
    
    subgraph "Filter Controls"
        SRC_FILTERS["Source checkboxes: c++, py"]
        CAT_FILTERS["Category checkboxes"]
    end
    
    HTML --> FILTERS
    HTML --> STATS
    HTML --> TABLE_CONTAINER
    FILTERS --> SRC_FILTERS
    FILTERS --> CAT_FILTERS
    
    MAIN_JS --> TABULATOR
    MAIN_JS --> FILTER_LOGIC
    MAIN_JS --> STATS_LOGIC
    MAIN_JS --> EVENT_HANDLERS
    
    DATA_JS --> TABULATOR
    EXTERNAL_LIBS --> TABULATOR
    
    SRC_FILTERS --> EVENT_HANDLERS
    CAT_FILTERS --> EVENT_HANDLERS
    EVENT_HANDLERS --> FILTER_LOGIC
    FILTER_LOGIC --> TABULATOR
    TABULATOR --> STATS_LOGIC
    STATS_LOGIC --> STATS
    TABULATOR --> TABLE_CONTAINER
```

Sources: [index.html:1-201](), [main.js:1-224]()

## HTML Page Structure

The interface is built around a single HTML file that provides the document structure, styling, and container elements for the dynamic content.

### Page Layout Components

| Component | Element ID | Purpose |
|-----------|------------|---------|
| Page Title | `.title` | Main heading and branding |
| Filter Section | N/A | Checkbox controls for filtering |
| Statistics Display | `#stats` | Real-time plugin counts and breakdowns |
| Table Container | `#plugin-table` | Tabulator table mount point |
| Loading Indicator | `#loading` | Initial loading state display |

### Styling System

The page implements a responsive design with dark mode support using CSS media queries:

```css
@media (prefers-color-scheme: dark) {
    body { color: #cdd9e5; background: #23272d; }
    span.stat-val { color: orange; }
}
```

The styling uses system fonts and provides visual hierarchy through font weights and spacing defined in [index.html:10-81]().

Sources: [index.html:84-201]()

## Table Configuration and Rendering

The interactive table is powered by the Tabulator library, configured to display plugin data with sorting, formatting, and linking capabilities.

**Table Column Configuration**
```mermaid
graph LR
    subgraph "Tabulator Configuration"
        CONFIG["Table Config Object"]
        DATA_SOURCE["data: tabledata"]
        LAYOUT["layout: fitColumns"]
        COLUMNS["columns array"]
    end
    
    subgraph "Column Definitions"
        NAME["Name: link formatter"]
        DESC["Desc: textarea formatter"]
        CATS["Cat: textarea formatter"]
        SRC["Src: plaintext formatter"]
        UPDATED["Updated: moment.js formatter"]
    end
    
    CONFIG --> DATA_SOURCE
    CONFIG --> LAYOUT
    CONFIG --> COLUMNS
    COLUMNS --> NAME
    COLUMNS --> DESC
    COLUMNS --> CATS
    COLUMNS --> SRC
    COLUMNS --> UPDATED
    
    NAME --> URL_FIELD["urlField: url"]
    NAME --> LABEL_FIELD["labelField: name"]
    UPDATED --> MOMENT_FORMAT["YYYYMMDD -> fromNow()"]
```

The table configuration in [main.js:2-19]() defines five columns with specific formatters:

- **Name**: Link formatter with `urlField` and `labelField` parameters for clickable plugin names
- **Desc**: Textarea formatter for multi-line descriptions  
- **Cat**: Textarea formatter for comma-separated categories
- **Src**: Plain text for source language
- **Updated**: Custom formatter using moment.js to display relative dates

Sources: [main.js:2-19]()

## Filter System Architecture

The filtering system allows users to narrow the plugin list by source language and category using checkbox controls.

**Filter Workflow Diagram**
```mermaid
flowchart TD
    subgraph "Filter State Management"
        SRC_ARRAY["src: []"]
        CATS_ARRAY["cats: []"]
        SRC_CHECKBOXES["src_checkboxes: ['#src-cpp', '#src-py']"]
        CATS_CHECKBOXES["cats_checkboxes: [category ids]"]
    end
    
    subgraph "Event Handling"
        USER_CLICK["User clicks checkbox"]
        UPDATE_FILTER["updateFilter()"]
        GET_CHECKED["getCheckedValues()"]
        REGISTER_UPDATE["registerUpdate()"]
    end
    
    subgraph "Filter Logic"
        CUSTOM_FILTER["customFilter(data)"]
        SRC_CHECK["src.includes(data.src)"]
        CATS_CHECK["data.cats.includes(cat)"]
        TABLE_FILTER["table.setFilter()"]
    end
    
    USER_CLICK --> UPDATE_FILTER
    UPDATE_FILTER --> GET_CHECKED
    GET_CHECKED --> SRC_ARRAY
    GET_CHECKED --> CATS_ARRAY
    SRC_ARRAY --> CUSTOM_FILTER
    CATS_ARRAY --> CUSTOM_FILTER
    CUSTOM_FILTER --> SRC_CHECK
    CUSTOM_FILTER --> CATS_CHECK
    UPDATE_FILTER --> TABLE_FILTER
    TABLE_FILTER --> TABULATOR_REDRAW["table.redraw()"]
    
    REGISTER_UPDATE --> SRC_CHECKBOXES
    REGISTER_UPDATE --> CATS_CHECKBOXES
```

### Filter Implementation Details

The `customFilter()` function in [main.js:38-55]() implements a two-stage filtering process:

1. **Source Language Filter**: Checks if `data.src` is included in the active `src` array
2. **Category Filter**: Iterates through active categories and checks if any match the plugin's categories

The filter arrays are populated by `getCheckedValues()` which scans checkbox states, and `updateFilter()` applies or clears the table filter based on whether any filters are active.

Sources: [main.js:24-55](), [main.js:184-210](), [main.js:216-223]()

## Statistics Display System

The interface provides real-time statistics about the filtered plugin dataset, including total count and breakdowns by language and category.

**Statistics Processing Pipeline**
```mermaid
graph TB
    subgraph "Data Processing"
        ROWS["Filtered table rows"]
        BUILD_STATS["buildStats(rows)"]
        DEFAULT_DICT["DefaultDict utility"]
        COUNT_LOGIC["Counting logic"]
    end
    
    subgraph "Data Structures"
        ZSRCS["zsrcs: language counts"]
        ZCATS["zcats: category counts"]
        SRC_STATS["src_stats: sorted pairs"]
        CAT_STATS["cat_stats: sorted pairs"]
    end
    
    subgraph "Display Elements"
        PLUGIN_COUNT["#plugin-count"]
        STATS_LANGUAGES["#stats-languages"]
        STATS_CATEGORIES["#stats-categories"]
        POPULATE_ELEMENTS["populateStatElements()"]
    end
    
    ROWS --> BUILD_STATS
    BUILD_STATS --> DEFAULT_DICT
    BUILD_STATS --> COUNT_LOGIC
    COUNT_LOGIC --> ZSRCS
    COUNT_LOGIC --> ZCATS
    ZSRCS --> SRC_STATS
    ZCATS --> CAT_STATS
    
    SRC_STATS --> POPULATE_ELEMENTS
    CAT_STATS --> POPULATE_ELEMENTS
    POPULATE_ELEMENTS --> STATS_LANGUAGES
    POPULATE_ELEMENTS --> STATS_CATEGORIES
    BUILD_STATS --> PLUGIN_COUNT
```

### Statistics Implementation

The `buildStats()` function in [main.js:121-146]() processes filtered table rows to generate counts:

- Uses `DefaultDict` utility class for automatic zero-initialization
- Counts source languages directly from `data.src`
- Splits and counts individual categories from comma-separated `data.cats` strings
- Applies `map_undefined()` and `_sortParenLast()` for presentation formatting

The `updateStats()` function is triggered on the `dataFiltered` event and updates the display elements with current counts.

Sources: [main.js:60-78](), [main.js:121-175]()

## Event Handling and User Interactions

The interface responds to user interactions through a coordinated event handling system that maintains filter state and updates the display.

**Event Flow Diagram**
```mermaid
sequenceDiagram
    participant User
    participant Checkbox
    participant updateFilter
    participant customFilter
    participant Tabulator
    participant updateStats
    participant DOM
    
    User->>Checkbox: clicks filter checkbox
    Checkbox->>updateFilter: change event
    updateFilter->>updateFilter: getCheckedValues()
    updateFilter->>Tabulator: setFilter(customFilter)
    Tabulator->>customFilter: for each row
    customFilter->>customFilter: apply filter logic
    customFilter-->>Tabulator: true/false
    Tabulator->>updateStats: dataFiltered event
    updateStats->>updateStats: buildStats()
    updateStats->>DOM: update statistics display
    Tabulator->>DOM: redraw table
```

### Event Registration

The `registerUpdate()` function in [main.js:216-220]() attaches change event handlers to all filter checkboxes. This creates a unified update mechanism where any filter change triggers the complete filter recalculation and table update cycle.

The table instance registers for the `dataFiltered` event in [main.js:20-22]() to automatically update statistics when the filtered dataset changes.

Sources: [main.js:212-223](), [main.js:20-22]()

## External Dependencies Integration

The interface integrates several external libraries to provide functionality beyond basic HTML and CSS:

| Library | Version | Purpose | Integration Point |
|---------|---------|---------|-------------------|
| Tabulator | Latest | Interactive table rendering | `#plugin-table` element |
| jQuery | 3.6.0 slim | DOM manipulation | Statistics and event handling |
| moment.js | Latest | Date formatting | "Updated" column formatter |

The libraries are loaded in [index.html:192-196]() and integrated through the main application logic in `main.js`.

Sources: [index.html:192-196]()

---

# Page: Static Documentation

# Static Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-template.md](README-template.md)
- [README.md](README.md)

</details>



This page documents the static documentation system that generates and maintains the `README.md` file, providing a comprehensive plugin catalog in standard Markdown format. This system serves as both a fallback interface for users who cannot access the interactive web version and as the primary repository documentation visible on GitHub.

For information about the interactive web interface that complements this static documentation, see [Interactive Web Interface](#3.1). For details about the generation tools that create this documentation, see [README Generation](#4.1).

## Purpose and Static Documentation Architecture

The static documentation system centers around the `README.md` file, which contains a comprehensive list of all IDA Pro plugins in a standardized format. This system uses a template-based approach where plugin data is injected into a predefined structure to create the final documentation.

### Template Processing Architecture

```mermaid
flowchart TD
    subgraph "Template System"
        TEMPLATE["README-template.md<br/>Static Template Structure"]
        PLACEHOLDER["__GENERATED_LIST__<br/>Injection Point"]
    end
    
    subgraph "Data Processing"
        JSDATA["data.js<br/>tabledata array"]
        GENREADME["gen_readme.py<br/>Template Processor"]
    end
    
    subgraph "Output"
        README["README.md<br/>Final Static Documentation"]
        GITHUB["GitHub Repository View"]
    end
    
    TEMPLATE --> GENREADME
    PLACEHOLDER --> GENREADME
    JSDATA --> GENREADME
    GENREADME --> README
    README --> GITHUB
    
    style TEMPLATE fill:#f9f9f9
    style README fill:#e8f5e8
    style GENREADME fill:#fff3e0
```

Sources: [README-template.md:1-29](), [README.md:1-20]()

The template system operates by maintaining a static structure in `README-template.md` with a special placeholder `__GENERATED_LIST__` that gets replaced with the dynamically generated plugin list during the build process.

## Template Structure and Components

The `README-template.md` file defines the structural framework for the final documentation:

### Header and Introduction Section
```markdown
# Interactive IDA Plugin List

This is a comprehensive list of plugins for [IDA Pro](https://hex-rays.com/products/ida-pro/) 
that is more _interactive_, that is, it can be sorted and filtered to help with finding 
plugins of interest.
```

### Navigation to Interactive Interface
The template includes prominent links directing users to the interactive version:
- Link to GitHub Pages hosted interface
- Call-to-action for the interactive list
- Explanation of enhanced features available in the web version

### Contribution Guidelines
The template embeds contribution instructions directly in the repository documentation, encouraging community participation through:
- Pull request submissions
- Data updates and corrections
- Direct communication channels

Sources: [README-template.md:2-13]()

## Static Plugin List Structure

The generated plugin list follows a consistent format for each entry, creating a standardized presentation of plugin information.

### Plugin Entry Format

```mermaid
graph TD
    subgraph "Plugin Entry Structure"
        NAME["Plugin Name<br/>* [name](url): description"]
        META["Metadata Line<br/>_Updated: YYYY MM DD &nbsp;&nbsp; Language: lang_"]
        BLANK["Blank Line<br/>Entry Separator"]
    end
    
    NAME --> META
    META --> BLANK
    
    style NAME fill:#f9f9f9
    style META fill:#e8f5e8
```

Sources: [README.md:15-1600]()

Each plugin entry in the static list contains:

| Component | Format | Example |
|-----------|--------|---------|
| **Name and Link** | `* [name](url): description` | `* [3DS-Code-Loader](https://github.com/...): IDA Pro 7.6 Plugin...` |
| **Update Date** | `_Updated: YYYY MM DD` | `_Updated: 2022 08 01` |
| **Language** | `Language: lang_` | `Language: C++_` |
| **Separator** | Blank line | |

### Metadata Formatting Standards

The static documentation uses specific formatting conventions:
- **Bullet Points**: Each plugin starts with `* ` for consistent list formatting
- **Date Format**: `YYYY MM DD` format for chronological sorting and readability
- **Language Tags**: Standardized language identifiers (Python, C++, JavaScript, etc.)
- **Emphasis**: Italic formatting for metadata using `_text_` syntax

Sources: [README.md:16-100]()

## Generation and Content Processing

The static documentation generation process transforms the structured data from `data.js` into formatted Markdown content.

### Data Transformation Pipeline

```mermaid
flowchart LR
    subgraph "Source Data"
        JSOBJ["JavaScript Objects<br/>{name, url, description, updated, language}"]
    end
    
    subgraph "Processing Logic"
        SORT["Alphabetical Sorting<br/>case-insensitive"]
        FORMAT["Markdown Formatting<br/>bullets, links, emphasis"]
        INJECT["Template Injection<br/>__GENERATED_LIST__ replacement"]
    end
    
    subgraph "Output Format"
        MARKDOWN["Formatted Markdown<br/>* [name](url): desc<br/>_Updated: date Language: lang_"]
    end
    
    JSOBJ --> SORT
    SORT --> FORMAT
    FORMAT --> INJECT
    INJECT --> MARKDOWN
    
    style JSOBJ fill:#fff3e0
    style MARKDOWN fill:#e8f5e8
```

Sources: Inferred from [README.md:14-1600]() structure and [README-template.md:15]()

### Content Organization Features

The static documentation includes:
- **Plugin Count**: Dynamic count display (`618 plugins` as shown in the current version)
- **Alphabetical Ordering**: Consistent sorting for easy manual navigation
- **URL Validation**: All plugin links maintained and verified during generation
- **Description Formatting**: Multi-line descriptions properly formatted with line breaks

## Integration with Repository Workflow

The static documentation serves multiple roles within the repository ecosystem:

### Repository Interface Integration

```mermaid
graph TB
    subgraph "GitHub Repository"
        README["README.md<br/>Primary Documentation"]
        REPO["Repository Root<br/>Default View"]
        SEARCH["GitHub Search<br/>Content Indexing"]
    end
    
    subgraph "User Access Patterns"
        DIRECT["Direct Repository Visit"]
        SEARCHENG["Search Engine Results"]
        MOBILE["Mobile/Limited JS Access"]
    end
    
    subgraph "Content Features"
        SEO["SEO-Friendly Content"]
        FALLBACK["Interactive Fallback"]
        ARCHIVE["Data Archive"]
    end
    
    DIRECT --> README
    SEARCHENG --> README
    MOBILE --> README
    README --> SEO
    README --> FALLBACK
    README --> ARCHIVE
    README --> REPO
    README --> SEARCH
    
    style README fill:#e8f5e8
    style REPO fill:#f9f9f9
```

Sources: [README.md:1-10](), [README-template.md:6-8]()

### Dual Interface Strategy

The static documentation implements a dual-interface approach:
- **Primary Interface**: Interactive web application for enhanced functionality
- **Secondary Interface**: Static Markdown for universal accessibility and backup
- **Cross-Referencing**: Clear navigation between static and interactive versions
- **Consistency**: Synchronized data between both interfaces

### Search Engine Optimization

The static format provides:
- **Crawlable Content**: All plugin information accessible to search engines
- **Structured Data**: Consistent formatting for automated processing
- **Link Authority**: Direct GitHub hosting with repository context
- **Content Permanence**: Stable URLs and content structure

Sources: [README.md:5-8](), [README-template.md:18-29]()

## Maintenance and Update Processes

The static documentation maintains synchronization with the dynamic data through automated generation processes, ensuring that updates to the plugin catalog are reflected in both the interactive and static interfaces without manual intervention.

This system provides a robust fallback mechanism while serving as the authoritative documentation for the repository, making the plugin catalog accessible across different user environments and technical constraints.

---

# Page: Build and Processing Tools

# Build and Processing Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-template.md](README-template.md)
- [tools/gen_readme.py](tools/gen_readme.py)
- [tools/readme_to_js.py](tools/readme_to_js.py)

</details>



This section documents the Python utilities that enable the dual-interface architecture of the ida-plugins repository by converting data between formats and generating documentation. These tools form the processing backbone that maintains consistency between the interactive web interface and static documentation.

For information about the core data management utility, see [Data Management Tools](#2.2). For details about the user-facing interfaces these tools generate, see [User Interfaces](#3).

## Architecture Overview

The build and processing tools implement a bidirectional conversion system between JavaScript and Markdown formats, enabling the repository to maintain both interactive and static presentations of the same plugin data.

### Tool Architecture

```mermaid
graph TB
    subgraph "Input_Sources"
        JS_DATA["data.js<br/>tabledata array"]
        MD_TEMPLATE["README-template.md<br/>Documentation template"]
        EXISTING_README["README.md<br/>Existing documentation"]
    end
    
    subgraph "Processing_Tools"
        JSSTORE["jsstore.py<br/>load_plugins()<br/>print_plugins()"]
        GEN_README["gen_readme.py<br/>gen_readme()<br/>output_plugins()"]
        README_TO_JS["readme_to_js.py<br/>produce_js()<br/>Entry class"]
    end
    
    subgraph "Output_Formats"
        STATIC_README["README.md<br/>Generated static list"]
        JS_OUTPUT["JavaScript data<br/>Converted from markdown"]
    end
    
    JS_DATA --> JSSTORE
    JSSTORE --> GEN_README
    MD_TEMPLATE --> GEN_README
    GEN_README --> STATIC_README
    
    EXISTING_README --> README_TO_JS
    README_TO_JS --> JS_OUTPUT
    
    JSSTORE --> README_TO_JS
```

**Sources:** [tools/gen_readme.py:1-108](), [tools/readme_to_js.py:1-66](), [README-template.md:1-29]()

### Processing Pipeline

The tools implement a complete bidirectional processing pipeline that maintains data consistency across formats while supporting different use cases and contribution workflows.

```mermaid
flowchart LR
    subgraph "Forward_Pipeline"
        DATA_JS["data.js<br/>tabledata"]
        LOAD_PLUGINS["jsstore.load_plugins()"]
        TEMPLATE_MERGE["Template injection<br/>GEN_MARKER replacement"]
        OUTPUT_MD["output_plugins()<br/>Markdown generation"]
        README_MD["README.md<br/>Static documentation"]
    end
    
    subgraph "Reverse_Pipeline"
        INPUT_README["README.md<br/>Manual edits"]
        ENTRY_PARSING["Entry() objects<br/>ENTRY_HEADER regex"]
        ATTRS_CONVERSION["to_attrs()<br/>Attribute mapping"]
        PRINT_PLUGINS["print_plugins()<br/>JS format output"]
        CONVERTED_JS["JavaScript data<br/>tabledata format"]
    end
    
    DATA_JS --> LOAD_PLUGINS
    LOAD_PLUGINS --> TEMPLATE_MERGE
    TEMPLATE_MERGE --> OUTPUT_MD
    OUTPUT_MD --> README_MD
    
    INPUT_README --> ENTRY_PARSING
    ENTRY_PARSING --> ATTRS_CONVERSION
    ATTRS_CONVERSION --> PRINT_PLUGINS
    PRINT_PLUGINS --> CONVERTED_JS
    
    style TEMPLATE_MERGE fill:#f9f9f9
    style ENTRY_PARSING fill:#f9f9f9
```

**Sources:** [tools/gen_readme.py:89-104](), [tools/readme_to_js.py:33-58](), [tools/gen_readme.py:65-87]()

## Template Processing System

The `gen_readme.py` tool implements a template-based documentation generation system using marker-based injection to maintain separation between static content and dynamic plugin data.

### Template Markers

| Marker | Purpose | Location | Behavior |
|--------|---------|----------|----------|
| `__SKIP__` | Skip template lines | [README-template.md:1]() | Prevents template metadata from appearing in output |
| `__GENERATED_LIST__` | Plugin injection point | [README-template.md:15]() | Replaced with formatted plugin list |

### Content Generation Process

The `output_plugins()` function implements a structured Markdown generation process:

1. **Plugin Validation** - Checks for required fields (`name`, `url`, `desc`)
2. **Description Processing** - Converts multiline descriptions using `desc_to_md()`
3. **Metadata Formatting** - Generates update dates and language information via `print_trailer()`
4. **Markdown Assembly** - Combines elements into standard Markdown list format

**Sources:** [tools/gen_readme.py:65-87](), [tools/gen_readme.py:20-34](), [tools/gen_readme.py:40-63]()

## Format Conversion Mechanics

The `readme_to_js.py` tool implements a reverse parser that extracts plugin data from Markdown documentation and converts it back to JavaScript format.

### Parsing Strategy

```mermaid
graph TD
    subgraph "Markdown_Input"
        MD_LINES["README.md lines"]
        HEADER_PATTERN["ENTRY_HEADER regex<br/>\\* \\[name\\]\\(url\\)"]
        DESC_LINES["Multi-line descriptions"]
    end
    
    subgraph "Object_Construction"
        ENTRY_CLASS["Entry() objects"]
        ATTRS_DICT["attrs dictionary"]
        DESC_ARRAY["desc array"]
    end
    
    subgraph "Output_Generation"
        TO_ATTRS["to_attrs() method"]
        PLUGINS_ARRAY["plugins array"]
        PRINT_PLUGINS_FUNC["print_plugins() call"]
    end
    
    MD_LINES --> HEADER_PATTERN
    HEADER_PATTERN --> ENTRY_CLASS
    DESC_LINES --> DESC_ARRAY
    
    ENTRY_CLASS --> ATTRS_DICT
    DESC_ARRAY --> ATTRS_DICT
    
    ATTRS_DICT --> TO_ATTRS
    TO_ATTRS --> PLUGINS_ARRAY
    PLUGINS_ARRAY --> PRINT_PLUGINS_FUNC
```

### Entry Object Model

The `Entry` class provides a structured approach to parsing and reconstructing plugin data:

- **Initialization** - Captures `name`, `url`, and first description line from regex match
- **Description Assembly** - Accumulates multi-line descriptions via `append()` method  
- **Attribute Export** - Converts to plugin data format using `to_attrs()` method

**Sources:** [tools/readme_to_js.py:18-31](), [tools/readme_to_js.py:13-15](), [tools/readme_to_js.py:33-58]()

## Integration Patterns

The processing tools integrate with the broader system through standardized interfaces and shared utility functions provided by the `jsstore` module.

### Shared Dependencies

Both processing tools rely on the `jsstore` module for:
- **Data Loading** - `load_plugins()` function for JavaScript data access
- **Output Formatting** - `print_plugins()` function for consistent JavaScript output
- **Format Validation** - Shared data structure expectations

### Language Mapping

The `gen_readme.py` tool includes a `SRC_MAP` dictionary for converting internal language codes to human-readable names:

```
{"c++": "C++", "py": "Python", "php": "PHP", "scm": "Scheme"}
```

This mapping ensures consistent presentation of technical metadata in the generated documentation.

**Sources:** [tools/gen_readme.py:14](), [tools/readme_to_js.py:9](), [tools/gen_readme.py:37-38]()

---

# Page: README Generation

# README Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-template.md](README-template.md)
- [tools/gen_readme.py](tools/gen_readme.py)

</details>



This document covers the `gen_readme.py` tool that generates the static README.md file by processing a template and injecting formatted plugin data from the JavaScript catalog. This system creates the static documentation interface that serves as the primary entry point for users browsing the repository on GitHub.

For information about the interactive web interface generation, see [Interactive Web Interface](#3.1). For details about the reverse process of parsing README content back to JavaScript format, see [Format Conversion](#4.2).

## System Overview

The README generation system transforms the centralized plugin data into a human-readable static document using template-based processing. The system reads the JavaScript data structure, formats it according to Markdown conventions, and injects it into a predefined template structure.

### README Generation Workflow

```mermaid
flowchart TD
    template["README-template.md"]
    jsdata["data.js"]
    genreadme["gen_readme.py"]
    jsstore["jsstore.load_plugins()"]
    readme["README.md"]
    
    template --> genreadme
    jsdata --> jsstore
    jsstore --> genreadme
    genreadme --> readme
    
    subgraph "Processing Functions"
        desctomd["desc_to_md()"]
        printtrailer["print_trailer()"]
        outputplugins["output_plugins()"]
    end
    
    genreadme --> desctomd
    genreadme --> printtrailer  
    genreadme --> outputplugins
```

Sources: [tools/gen_readme.py:1-108](), [README-template.md:1-29]()

## Template Processing Mechanism

The system uses marker-based template processing to identify content sections and injection points within the template file.

### Template Markers and Processing Logic

| Marker | Purpose | Action |
|--------|---------|--------|
| `__SKIP__` | Skip template lines | Line containing this marker is not included in output |
| `__GENERATED_LIST__` | Plugin injection point | Replaced with formatted plugin list and count |

The core processing logic in `gen_readme()` function handles template parsing:

```mermaid
flowchart LR
    readtemplate["Read template line"]
    checkskip["Contains __SKIP__?"]
    checkgen["Contains __GENERATED_LIST__?"]
    printcount["Print plugin count"]
    calloutput["Call output_plugins()"]
    printline["Print template line"]
    
    readtemplate --> checkskip
    checkskip -->|Yes| readtemplate
    checkskip -->|No| checkgen
    checkgen -->|Yes| printcount
    printcount --> calloutput
    checkgen -->|No| printline
    calloutput --> readtemplate
    printline --> readtemplate
```

Sources: [tools/gen_readme.py:89-104](), [README-template.md:1,15]()

## Plugin Data Formatting

The system converts JavaScript plugin objects into Markdown list format through a multi-step formatting process.

### Description Processing

The `desc_to_md()` function handles multiline descriptions and bullet point formatting:

- Splits descriptions on newline characters
- Converts bullet points (`*`) to nested Markdown lists with proper indentation
- Preserves paragraph structure while ensuring Markdown compatibility

```mermaid
graph TD
    rawdesc["Raw Description String"]
    splitlines["Split on newlines"]
    checkbullet["Line starts with '*'?"]
    addempty["Add empty line if first bullet"]
    indent["Add '  ' + line (nested list)"]
    addnormal["Add line as-is"]
    result["Formatted Markdown Lines"]
    
    rawdesc --> splitlines
    splitlines --> checkbullet
    checkbullet -->|Yes| addempty
    addempty --> indent
    checkbullet -->|No| addnormal
    indent --> result
    addnormal --> result
```

Sources: [tools/gen_readme.py:20-35]()

### Metadata Trailer Generation

The `print_trailer()` function formats plugin metadata into readable trailers:

#### Language Mapping
- Uses `SRC_MAP` dictionary to convert file extensions to human-readable language names
- Maps: `c++` → `C++`, `py` → `Python`, `php` → `PHP`, `scm` → `Scheme`

#### Date Formatting
- Processes 8-character date strings (YYYYMMDD format)
- Formats as "Updated: YYYY MM DD" with spaces

Sources: [tools/gen_readme.py:37-63]()

## Output Generation Process

The `output_plugins()` function orchestrates the complete plugin list generation with validation and formatting.

### Plugin Processing Pipeline

```mermaid
flowchart TD
    pluginarray["Plugin Array from jsstore"]
    validate["Validate required fields"]
    incomplete["Log incomplete plugin"]
    formatdesc["desc_to_md()"]
    printentry["Print Markdown list entry"]
    printtrailer["print_trailer()"]
    nextplugin["Process next plugin"]
    
    pluginarray --> validate
    validate -->|Missing name/url/desc| incomplete
    validate -->|Complete| formatdesc
    incomplete --> nextplugin
    formatdesc --> printentry
    printentry --> printtrailer
    printtrailer --> nextplugin
    
    subgraph "Required Fields"
        reqname["name"]
        requrl["url"] 
        reqdesc["desc"]
    end
```

### Markdown Output Format

Each plugin entry follows this structure:
- List item with plugin name as link: `* [name](url): description`
- Multiline descriptions with proper indentation
- Metadata trailer with update date and language information
- Italic formatting for metadata using `_text_`

Sources: [tools/gen_readme.py:65-87]()

## Integration with Build Pipeline

The README generation system integrates with the broader build and processing pipeline through standardized interfaces and data formats.

### Command Line Interface

The system operates as a standalone script with hardcoded template and data file paths:
- Template: `README-template.md`
- Data source: `data.js`
- Output: Written to stdout for shell redirection

### Data Dependencies

```mermaid
graph LR
    subgraph "Input Dependencies"
        template["README-template.md"]
        datajs["data.js"]
        jsstore["jsstore.py"]
    end
    
    subgraph "gen_readme.py"
        loadfunc["jsstore.load_plugins()"]
        genfunc["gen_readme()"]
    end
    
    subgraph "Output"
        readmemd["README.md"]
    end
    
    datajs --> loadfunc
    jsstore --> loadfunc
    template --> genfunc
    loadfunc --> genfunc
    genfunc --> readmemd
```

The system relies on the `jsstore` module for data loading and validation, ensuring consistency with other processing tools in the pipeline.

Sources: [tools/gen_readme.py:14,92,107]()

---

# Page: Format Conversion

# Format Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/readme_to_js.py](tools/readme_to_js.py)

</details>



## Purpose and Scope

This document covers the `readme_to_js.py` utility that converts Markdown plugin lists back into JavaScript data structures, enabling bidirectional data flow between the static documentation and interactive web interface. This tool parses structured plugin entries from README.md files and outputs JavaScript-compatible data that can be integrated with the core data system.

For documentation generation from JavaScript to Markdown, see [README Generation](#4.1). For core data management functionality, see [Data Management Tools](#2.2).

## Overview

The format conversion system provides reverse data flow capability, allowing plugin information maintained in Markdown format to be converted back into the JavaScript `tabledata` structure used by the interactive interface. This enables flexible maintenance workflows where contributors can edit either the Markdown documentation or JavaScript data, with tools to synchronize between formats.

```mermaid
flowchart LR
    subgraph "Input"
        README["README.md<br/>Markdown Plugin List"]
    end
    
    subgraph "Processing"
        PARSER["readme_to_js.py<br/>Markdown Parser"]
        REGEX["ENTRY_HEADER regex<br/>Plugin Entry Pattern"]
        ENTRY["Entry class<br/>Data Structure"]
    end
    
    subgraph "Output"
        JSDATA["JavaScript Data<br/>tabledata format"]
    end
    
    README --> PARSER
    PARSER --> REGEX
    REGEX --> ENTRY
    ENTRY --> JSDATA
    
    subgraph "Integration"
        JSSTORE["jsstore.py<br/>print_plugins()"]
    end
    
    PARSER --> JSSTORE
    JSSTORE --> JSDATA
```

Sources: [tools/readme_to_js.py:1-66]()

## Core Components

### Entry Class

The `Entry` class represents individual plugin entries during parsing, accumulating description text across multiple lines before converting to the final data structure.

```mermaid
classDiagram
    class Entry {
        +dict attrs
        +list desc
        +__init__(name, url, desc1)
        +append(desc)
        +to_attrs() dict
    }
    
    class ENTRY_HEADER {
        +regex pattern
        +matches plugin headers
    }
    
    Entry --> ENTRY_HEADER : "parsed by"
```

| Attribute | Type | Purpose |
|-----------|------|---------|
| `attrs` | dict | Stores name and URL from header line |
| `desc` | list | Accumulates description lines |
| `to_attrs()` | method | Converts to jsstore-compatible format |

Sources: [tools/readme_to_js.py:18-31]()

### Pattern Matching

The regex pattern `ENTRY_HEADER` identifies plugin entries in Markdown list format:

```
* [plugin-name](plugin-url): plugin-desc
```

The pattern extracts three named groups: `name`, `url`, and `desc` from each plugin header line.

Sources: [tools/readme_to_js.py:13-15]()

## Conversion Algorithm

The `produce_js()` function implements a state-machine parser that processes README.md line by line:

```mermaid
stateDiagram-v2
    [*] --> ReadingFile
    ReadingFile --> CheckHeader: "for each line"
    CheckHeader --> SkipComment: "line starts with #"
    CheckHeader --> MatchEntry: "ENTRY_HEADER regex match"
    CheckHeader --> AppendDesc: "continuation line with text"
    CheckHeader --> IgnoreLine: "empty line or no match"
    
    SkipComment --> ReadingFile
    MatchEntry --> SavePrevious: "if previous entry exists"
    SavePrevious --> CreateNew
    MatchEntry --> CreateNew: "if first entry"
    CreateNew --> ReadingFile
    AppendDesc --> ReadingFile
    IgnoreLine --> ReadingFile
    
    ReadingFile --> OutputJS: "end of file"
    OutputJS --> [*]
```

### Processing Logic

1. **Header Detection**: Lines matching `ENTRY_HEADER` regex create new `Entry` objects
2. **Description Accumulation**: Non-empty continuation lines append to current entry's description
3. **Comment Filtering**: Lines starting with `#` are ignored
4. **Entry Completion**: When a new header is found, the previous entry is finalized and added to the plugin list

Sources: [tools/readme_to_js.py:33-58]()

## Integration Points

### jsstore Module Integration

The converter relies on `jsstore.print_plugins()` to output the final JavaScript data structure in the correct format:

```mermaid
flowchart TD
    subgraph "readme_to_js.py"
        PARSE["produce_js()"]
        ENTRIES["Entry objects"]
        ATTRS["to_attrs() conversion"]
    end
    
    subgraph "jsstore.py"
        PRINT["print_plugins()"]
        FORMAT["JavaScript formatting"]
    end
    
    PARSE --> ENTRIES
    ENTRIES --> ATTRS
    ATTRS --> PRINT
    PRINT --> FORMAT
    
    FORMAT --> OUTPUT["stdout:<br/>JavaScript data"]
```

### Command Line Interface

The tool expects a single argument specifying the README.md file path:

```bash
python readme_to_js.py path-to-readme.md
```

Sources: [tools/readme_to_js.py:9](), [tools/readme_to_js.py:57](), [tools/readme_to_js.py:60-65]()

## Data Flow Integration

The format conversion tool enables bidirectional synchronization within the larger system architecture:

```mermaid
flowchart LR
    subgraph "Static Documentation"
        README["README.md"]
        TEMPLATE["README-template.md"]
    end
    
    subgraph "Data Processing"
        GENREADME["gen_readme.py"]
        READMEJS["readme_to_js.py"]
        JSSTORE["jsstore.py"]
    end
    
    subgraph "Core Data"
        DATAJS["data.js<br/>tabledata"]
    end
    
    subgraph "Interactive Interface"
        WEBAPP["index.html + main.js"]
    end
    
    DATAJS --> GENREADME
    TEMPLATE --> GENREADME
    GENREADME --> README
    README --> READMEJS
    READMEJS --> JSSTORE
    JSSTORE --> DATAJS
    DATAJS --> WEBAPP
    
    README -.-> WEBAPP : "GitHub Pages link"
```

This bidirectional capability allows the system to maintain consistency between the static documentation and interactive data formats, supporting diverse contribution workflows and ensuring data integrity across both presentation interfaces.

Sources: [tools/readme_to_js.py:1-66]()

---

# Page: External Dependencies

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/DEPENDENCIES.md](lib/DEPENDENCIES.md)
- [lib/tabulator.min.css](lib/tabulator.min.css)
- [lib/tabulator.min.js](lib/tabulator.min.js)

</details>



This document covers the third-party libraries and external dependencies used by the ida-plugins repository system. These dependencies primarily support the interactive web interface hosted on GitHub Pages, providing table functionality, DOM manipulation, and date formatting capabilities.

For information about how these dependencies are integrated into the interactive web interface, see [Interactive Web Interface](#3.1). For styling and theming systems that work with these libraries, see [Styling and Themes](#5.3).

## Overview

The ida-plugins system relies on three core external JavaScript libraries to power its interactive web interface. These dependencies are stored in the `lib/` directory and provide essential functionality for the GitHub Pages hosted plugin browser.

## Dependency Architecture

```mermaid
graph TB
    subgraph "External Dependencies"
        TAB["tabulator.min.js<br/>tabulator.min.css<br/>tabulator_midnight.min.css"]
        JQ["jquery-3.6.0.slim.min.js"]
        MOM["moment.min.js"]
    end
    
    subgraph "Application Layer"
        MAIN["main.js<br/>Application Logic"]
        HTML["index.html<br/>Page Structure"]
    end
    
    subgraph "Core Functionality"
        TABLE["Interactive Table<br/>Filtering & Sorting"]
        DOM["DOM Manipulation<br/>Event Handling"]
        DATE["Date Formatting<br/>Relative Time Display"]
    end
    
    TAB --> TABLE
    JQ --> DOM
    MOM --> DATE
    
    TABLE --> MAIN
    DOM --> MAIN
    DATE --> MAIN
    
    MAIN --> HTML
    
    style TAB fill:#e1f5fe
    style JQ fill:#e8f5e8
    style MOM fill:#fff3e0
```

Sources: [lib/DEPENDENCIES.md:1-20](), [lib/tabulator.min.js:1-2](), [lib/tabulator.min.css:1-2]()

## Integration Points

The external dependencies integrate with the system through specific loading patterns and initialization sequences in the interactive web interface.

```mermaid
flowchart LR
    subgraph "Dependency Loading"
        A["index.html<br/>Script Tags"]
        B["lib/jquery-3.6.0.slim.min.js"]
        C["lib/moment.min.js"] 
        D["lib/tabulator.min.js"]
        E["lib/tabulator.min.css"]
    end
    
    subgraph "Initialization"
        F["main.js<br/>$(document).ready()"]
        G["new Tabulator()"]
        H["moment().format()"]
    end
    
    subgraph "Runtime Functions"
        I["Table Rendering"]
        J["Data Filtering"]
        K["Date Processing"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> F
    C --> H
    D --> G
    
    F --> I
    G --> J
    H --> K
```

Sources: [lib/DEPENDENCIES.md:3-19]()

## Core Dependencies

### Tabulator (v5.1.8)
Primary table library providing interactive data grid functionality with advanced filtering, sorting, and rendering capabilities.

**Files:**
- `tabulator.min.js` - Core JavaScript library
- `tabulator.min.css` - Base styling
- `tabulator_midnight.min.css` - Dark theme variant

**License:** MIT
**Repository:** [olifolkerd/tabulator](https://github.com/olifolkerd/tabulator)
**Commit:** 28180b8

### jQuery (v3.6.0)
DOM manipulation and event handling library used for application initialization and utility functions.

**Files:**
- `jquery-3.6.0.slim.min.js` - Slim build without AJAX components

**License:** MIT
**Repository:** [jquery/jquery](https://github.com/jquery/jquery)

### moment.js (v2.9.3)
Date and time manipulation library for formatting timestamps and relative date displays.

**Files:**
- `moment.min.js` - Core library

**License:** MIT
**Repository:** [moment/moment](https://github.com/moment/moment)
**Commit:** 57c9062

Sources: [lib/DEPENDENCIES.md:3-19]()

## File Organization

| Library | File Path | Purpose | Size |
|---------|-----------|---------|------|
| Tabulator | `lib/tabulator.min.js` | Core table functionality | ~284KB |
| Tabulator | `lib/tabulator.min.css` | Base table styling | ~32KB |
| Tabulator | `lib/tabulator_midnight.min.css` | Dark theme styling | ~32KB |
| jQuery | `lib/jquery-3.6.0.slim.min.js` | DOM manipulation | ~85KB |
| moment.js | `lib/moment.min.js` | Date formatting | ~52KB |

Sources: [lib/DEPENDENCIES.md:6-13](), [lib/DEPENDENCIES.md:15-19]()

---

# Page: Table and UI Libraries

# Table and UI Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/DEPENDENCIES.md](lib/DEPENDENCIES.md)
- [lib/tabulator.min.css](lib/tabulator.min.css)
- [lib/tabulator.min.js](lib/tabulator.min.js)

</details>



This document covers the external JavaScript libraries that power the interactive web interface of the ida-plugins repository. These libraries provide the table rendering, DOM manipulation, and date formatting capabilities for the GitHub Pages hosted interactive catalog.

For information about the core data structure that feeds these UI libraries, see [Plugin Data Structure](#2.1). For details about the overall interactive web interface implementation, see [Interactive Web Interface](#3.1).

## Purpose and Integration

The table and UI libraries form the foundation of the interactive frontend, transforming the static plugin data from `data.js` into a dynamic, searchable, and sortable interface. The three core libraries work together to create a responsive user experience for browsing the IDA Pro plugin catalog.

```mermaid
graph TD
    subgraph "External Libraries"
        TABULATOR["tabulator.min.js<br/>Table Rendering Engine"]
        JQUERY["jquery-3.6.0.slim.min.js<br/>DOM Manipulation"]
        MOMENT["moment.min.js<br/>Date Formatting"]
    end
    
    subgraph "Application Layer"
        MAINJS["main.js<br/>Application Logic"]
        INDEXHTML["index.html<br/>Page Structure"]
    end
    
    subgraph "Data Layer"
        DATAJS["data.js<br/>tabledata array"]
    end
    
    subgraph "Styling"
        TABULATORCSS["tabulator.min.css<br/>Base Table Styles"]
        MIDNIGHTCSS["tabulator_midnight.min.css<br/>Dark Theme"]
    end
    
    DATAJS --> MAINJS
    TABULATOR --> MAINJS
    JQUERY --> MAINJS
    MOMENT --> MAINJS
    MAINJS --> INDEXHTML
    TABULATORCSS --> INDEXHTML
    MIDNIGHTCSS --> INDEXHTML
```

Sources: [lib/DEPENDENCIES.md:1-20](), [index.html](), [main.js]()

## Tabulator Table Library

Tabulator serves as the primary table rendering engine, providing advanced features like virtual scrolling, column sorting, filtering, and responsive design. The library transforms the raw plugin data into an interactive table interface.

### Core Configuration

The Tabulator instance is configured with specific column definitions that map to the plugin data structure:

```mermaid
graph LR
    subgraph "Tabulator Configuration"
        CONFIG["Table Configuration"]
        COLUMNS["Column Definitions"]
        FORMATTERS["Custom Formatters"]
        FILTERS["Filter Functions"]
    end
    
    subgraph "Data Processing"
        TABLEDATA["tabledata array"]
        PLUGINOBJ["Plugin Objects"]
    end
    
    subgraph "Rendered Output"
        TABLE["Interactive Table"]
        SORTING["Sort Controls"]
        FILTERING["Filter UI"]
        PAGINATION["Virtual Scrolling"]
    end
    
    TABLEDATA --> CONFIG
    PLUGINOBJ --> COLUMNS
    CONFIG --> TABLE
    COLUMNS --> SORTING
    FORMATTERS --> TABLE
    FILTERS --> FILTERING
    TABLE --> PAGINATION
```

### Library Specifications

| Property | Value | Purpose |
|----------|-------|---------|
| Version | 5.1.8 | Stable release with virtual DOM support |
| License | MIT | Permissive open source license |
| Repository | olifolkerd/tabulator | Main development repository |
| Files | `tabulator.min.js`, `tabulator.min.css` | Core library and base styling |

Sources: [lib/DEPENDENCIES.md:3-7]()

## jQuery Integration

jQuery provides DOM manipulation utilities and cross-browser compatibility. The system uses the slim build which excludes AJAX and effects modules, focusing on core DOM operations.

### Usage Patterns

```mermaid
graph TD
    subgraph "jQuery Operations"
        SELECTORS["Element Selection"]
        EVENTS["Event Handling"]
        MANIPULATION["DOM Manipulation"]
        UTILITIES["Utility Functions"]
    end
    
    subgraph "Application Integration"
        INITIALIZATION["Table Initialization"]
        UIUPDATES["UI State Updates"]
        STATISTICS["Statistics Display"]
        RESPONSIVE["Responsive Behavior"]
    end
    
    SELECTORS --> INITIALIZATION
    EVENTS --> UIUPDATES
    MANIPULATION --> STATISTICS
    UTILITIES --> RESPONSIVE
```

### Library Specifications

| Property | Value | Purpose |
|----------|-------|---------|
| Version | 3.6.0 | Modern jQuery with ES6+ support |
| Build | Slim | Reduced size, core functionality only |
| License | MIT | Permissive open source license |
| Repository | jquery/jquery | Official jQuery repository |

Sources: [lib/DEPENDENCIES.md:15-19]()

## Moment.js Date Formatting

Moment.js handles date parsing, formatting, and manipulation for timestamp columns in the plugin data. It provides consistent date display across different locales and formats.

### Date Processing Pipeline

```mermaid
graph LR
    subgraph "Input Sources"
        RAWDATES["Raw Date Strings"]
        TIMESTAMPS["Unix Timestamps"]
        ISODATES["ISO Date Strings"]
    end
    
    subgraph "Moment.js Processing"
        PARSING["Date Parsing"]
        FORMATTING["Format Application"]
        VALIDATION["Date Validation"]
    end
    
    subgraph "Display Output"
        READABLE["Human Readable Dates"]
        RELATIVE["Relative Time"]
        SORTABLE["Sortable Format"]
    end
    
    RAWDATES --> PARSING
    TIMESTAMPS --> PARSING
    ISODATES --> PARSING
    PARSING --> FORMATTING
    FORMATTING --> VALIDATION
    VALIDATION --> READABLE
    VALIDATION --> RELATIVE
    VALIDATION --> SORTABLE
```

### Library Specifications

| Property | Value | Purpose |
|----------|-------|---------|
| Version | 2.9.3 | Stable legacy version |
| License | MIT | Permissive open source license |
| Repository | moment/moment | Official Moment.js repository |
| Status | Legacy | Maintained but in legacy mode |

Sources: [lib/DEPENDENCIES.md:9-13]()

## File Organization and Loading

The library files are organized in the `lib/` directory with specific loading order requirements and dependency relationships.

```mermaid
graph TD
    subgraph "Static Assets"
        LIBDIR["lib/ directory"]
        TABULATORJS["tabulator.min.js"]
        TABULATORCSS["tabulator.min.css"]
        MIDNIGHTCSS["tabulator_midnight.min.css"]
        JQUERYJS["jquery-3.6.0.slim.min.js"]
        MOMENTJS["moment.min.js"]
    end
    
    subgraph "Loading Sequence"
        STEP1["1. jQuery Foundation"]
        STEP2["2. Moment.js Utilities"]
        STEP3["3. Tabulator Core"]
        STEP4["4. Application Logic"]
    end
    
    subgraph "Runtime Dependencies"
        JQUERYDEP["jQuery Global"]
        MOMENTDEP["moment Global"]
        TABULATORDEP["Tabulator Constructor"]
    end
    
    LIBDIR --> TABULATORJS
    LIBDIR --> TABULATORCSS
    LIBDIR --> MIDNIGHTCSS
    LIBDIR --> JQUERYJS
    LIBDIR --> MOMENTJS
    
    JQUERYJS --> STEP1
    MOMENTJS --> STEP2
    TABULATORJS --> STEP3
    STEP3 --> STEP4
    
    STEP1 --> JQUERYDEP
    STEP2 --> MOMENTDEP
    STEP3 --> TABULATORDEP
```

### Integration Architecture

The libraries integrate with the main application through a carefully orchestrated initialization sequence that ensures proper dependency resolution and feature availability.

```mermaid
graph LR
    subgraph "Library Integration Points"
        DOMREADY["DOM Ready Event"]
        DATALOADED["Data Loaded Event"]
        TABLECONFIG["Table Configuration"]
        EVENTBINDING["Event Binding"]
    end
    
    subgraph "Application State"
        APPINIT["Application Init"]
        TABLEINIT["Table Initialization"]
        UIREADY["UI Ready State"]
        INTERACTIVE["Interactive Mode"]
    end
    
    DOMREADY --> APPINIT
    DATALOADED --> TABLEINIT
    TABLECONFIG --> TABLEINIT
    EVENTBINDING --> UIREADY
    UIREADY --> INTERACTIVE
    
    APPINIT --> TABLECONFIG
    TABLEINIT --> EVENTBINDING
```

Sources: [lib/DEPENDENCIES.md:1-20](), [lib/tabulator.min.js:1-2](), [lib/tabulator.min.css:1-2]()

---

# Page: Utility Libraries

# Utility Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/DEPENDENCIES.md](lib/DEPENDENCIES.md)
- [lib/moment.min.js](lib/moment.min.js)

</details>



This document covers supporting JavaScript libraries used by the ida-plugins system for specialized functionality beyond table rendering and UI manipulation. These utilities provide essential services like date formatting and data processing that enhance the user experience of the interactive web interface.

For information about table rendering and DOM manipulation libraries, see [Table and UI Libraries](#5.1). For styling and theming components, see [Styling and Themes](#5.3).

## Overview

The utility libraries in this system provide specialized functionality that supports the core interactive features. The primary utility library is moment.js, which handles all date formatting operations in the web interface. These libraries are integrated through the HTML dependency loading system and work in conjunction with the main application logic.

**Sources:** [lib/DEPENDENCIES.md:1-20]()

## moment.js Date Formatting Library

The system uses moment.js version 2.9.3 as its primary date formatting utility. This library provides comprehensive date parsing, formatting, and manipulation capabilities that are essential for displaying plugin update dates and timestamps in a user-friendly format.

### Library Specifications

| Property | Value |
|----------|-------|
| **Library** | moment.js |
| **Version** | 2.9.3 (commit 57c9062) |
| **License** | MIT |
| **Repository** | [moment/moment](https://github.com/moment/moment) |
| **File** | `moment.min.js` |

### Integration Architecture

```mermaid
graph TB
    subgraph "Frontend Application Stack"
        HTML[index.html]
        MAINJS[main.js]
        TABULATOR[tabulator.min.js]
    end
    
    subgraph "Utility Layer"
        MOMENT[moment.min.js]
        JQUERY[jquery-3.6.0.slim.min.js]
    end
    
    subgraph "Data Processing"
        TABLEDATA[tabledata array]
        DATEFIELDS["Date fields in plugin records"]
    end
    
    HTML --> MOMENT
    MAINJS --> MOMENT
    MOMENT --> DATEFIELDS
    TABULATOR --> MOMENT
    TABLEDATA --> DATEFIELDS
    
    MOMENT -.-> JQUERY
```

**Sources:** [lib/DEPENDENCIES.md:9-13](), [lib/moment.min.js:1-2]()

### Date Processing Workflow

The moment.js library integrates into the plugin data display pipeline to transform raw date strings into formatted, user-readable timestamps. This process occurs during table rendering and real-time filtering operations.

```mermaid
flowchart LR
    subgraph "Raw Data"
        PLUGINDATA["Plugin metadata with date strings"]
        RAWDATES["ISO date strings / timestamps"]
    end
    
    subgraph "moment.js Processing"
        PARSE["moment(dateString)"]
        FORMAT["format() methods"]
        RELATIVE["fromNow() relative dates"]
    end
    
    subgraph "Rendered Output"
        TABLECELLS["Formatted table cells"]
        TOOLTIPS["Human-readable tooltips"]
        SORTING["Sortable date columns"]
    end
    
    PLUGINDATA --> PARSE
    RAWDATES --> PARSE
    PARSE --> FORMAT
    PARSE --> RELATIVE
    FORMAT --> TABLECELLS
    RELATIVE --> TOOLTIPS
    FORMAT --> SORTING
```

**Sources:** [lib/DEPENDENCIES.md:9-13]()

## Library Loading and Dependencies

The utility libraries are loaded through a structured dependency hierarchy in the HTML document. moment.js loads independently but integrates with other frontend components through the main application script.

### Dependency Resolution Order

```mermaid
graph TD
    subgraph "Load Sequence"
        STEP1["1. jQuery (DOM foundation)"]
        STEP2["2. moment.js (date utilities)"]
        STEP3["3. Tabulator (table engine)"]
        STEP4["4. main.js (application logic)"]
    end
    
    subgraph "Integration Points"
        DOMREADY["DOM ready events"]
        DATEFORMAT["Date formatting calls"]
        TABLERENDER["Table cell rendering"]
    end
    
    STEP1 --> STEP2
    STEP2 --> STEP3
    STEP3 --> STEP4
    
    STEP2 --> DATEFORMAT
    STEP4 --> TABLERENDER
    DATEFORMAT --> TABLERENDER
```

**Sources:** [lib/DEPENDENCIES.md:1-20]()

## Version Management and Compatibility

The system maintains specific versions of utility libraries to ensure consistent behavior and compatibility. The moment.js version (2.9.3) is locked to maintain stable date formatting behavior across different browser environments.

### Version Tracking

| Component | Version Control | Location |
|-----------|----------------|----------|
| **Version Definition** | Explicit in DEPENDENCIES.md | [lib/DEPENDENCIES.md:12]() |
| **Git Commit Reference** | 57c9062 | [lib/DEPENDENCIES.md:12]() |
| **Minified Source** | Compressed production build | [lib/moment.min.js:1-2]() |
| **License Compliance** | MIT license referenced | [lib/DEPENDENCIES.md:11]() |

**Sources:** [lib/DEPENDENCIES.md:9-13](), [lib/moment.min.js:1-2]()

## Integration with Core System

The utility libraries integrate seamlessly with the core plugin catalog system by providing essential date processing capabilities that enhance the user interface without interfering with the core data management functions.

```mermaid
graph LR
    subgraph "Core Data System"
        DATAJS[data.js]
        PLUGINRECORDS["Plugin records"]
    end
    
    subgraph "Utility Processing"
        MOMENTJS[moment.min.js]
        DATEOPS["Date operations"]
    end
    
    subgraph "UI Presentation"
        TABULATOR["Interactive table"]
        FORMATTEDDATES["Human-readable dates"]
    end
    
    DATAJS --> PLUGINRECORDS
    PLUGINRECORDS --> DATEOPS
    MOMENTJS --> DATEOPS
    DATEOPS --> FORMATTEDDATES
    FORMATTEDDATES --> TABULATOR
```

**Sources:** [lib/DEPENDENCIES.md:9-13]()

---

# Page: Styling and Themes

# Styling and Themes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/tabulator_midnight.min.css](lib/tabulator_midnight.min.css)
- [lib/tabulator_midnight_override.css](lib/tabulator_midnight_override.css)

</details>



This document covers the CSS theming system used by the interactive web interface, specifically the Tabulator table library's midnight theme and custom color overrides. The styling system provides a dark theme optimized for the plugin catalog's interactive table display.

For information about the underlying table functionality and JavaScript integration, see [Table and UI Libraries](#5.1).

## Theme Architecture

The styling system follows a layered approach where a base theme provides comprehensive styling, and custom overrides modify specific visual elements to match the project's design requirements.

```mermaid
graph TD
    subgraph "Interactive Web Interface"
        HTML[index.html] --> TAB[Tabulator Table]
    end
    
    subgraph "CSS Theme Stack"
        BASE[tabulator_midnight.min.css] --> OVERRIDE[tabulator_midnight_override.css]
        OVERRIDE --> FINAL["Final Rendered Styles"]
    end
    
    subgraph "Theme Components"
        HEADER["Header Styling<br/>#333 background"]
        ROWS["Row Styling<br/>Alternating colors"]
        INTERACT["Interactive Elements<br/>Hover states"]
        FILTER["Filter Components<br/>Input styling"]
    end
    
    TAB --> BASE
    BASE --> HEADER
    BASE --> ROWS
    BASE --> INTERACT
    BASE --> FILTER
    
    OVERRIDE --> ROWS
    FINAL --> TAB
```

**Sources:** [lib/tabulator_midnight.min.css:1-1](), [lib/tabulator_midnight_override.css:1-17]()

## Midnight Theme Base

The `tabulator_midnight.min.css` file provides the complete base theme for the Tabulator library. This minified CSS file contains all styling rules for table components, interactive elements, and visual states.

### Core Visual Elements

| Component | Base Color | Description |
|-----------|------------|-------------|
| Table Container | `#222` | Main table background |
| Header | `#333` | Column headers background |
| Standard Rows | `#666` | Default row background |
| Even Rows | `#444` | Alternating row background |
| Text | `#fff` | Primary text color |
| Borders | `#888`, `#999` | Various border elements |

### Key Style Classes

The midnight theme defines numerous CSS classes that control table appearance:

- `.tabulator` - Main container styling with dark background
- `.tabulator-header` - Header section with `#333` background and white text
- `.tabulator-row` - Row styling with hover states and selection indicators
- `.tabulator-cell` - Individual cell formatting and overflow handling
- `.tabulator-footer` - Footer area for pagination controls

**Sources:** [lib/tabulator_midnight.min.css:1-1]()

## Custom Override System

The `tabulator_midnight_override.css` file provides targeted modifications to the base midnight theme, specifically adjusting row colors to better match the project's visual design.

```mermaid
graph LR
    subgraph "Override Cascade"
        STANDARD[".tabulator-row<br/>#cdd9e5 text<br/>#33373d background"]
        EVEN[".tabulator-row.tabulator-row-even<br/>#23272d background"]
        HOVER[".tabulator-row.tabulator-selectable:hover<br/>#1b1e23 background"]
    end
    
    subgraph "Visual States"
        STATE1["Normal Row<br/>Lighter gray"]
        STATE2["Even Row<br/>Darker gray"]
        STATE3["Hover State<br/>Darkest gray"]
    end
    
    STANDARD --> STATE1
    EVEN --> STATE2
    HOVER --> STATE3
```

### Override Specifications

The custom overrides modify three key row states:

1. **Standard Rows** [`lib/tabulator_midnight_override.css:5-8`]()
   - Text color: `#cdd9e5` (light gray-blue)
   - Background: `#33373d` (medium dark gray)

2. **Even Rows** [`lib/tabulator_midnight_override.css:10-12`]()
   - Background: `#23272d` (darker gray for alternation)

3. **Hover State** [`lib/tabulator_midnight_override.css:14-16`]()
   - Background: `#1b1e23` (darkest gray for interaction feedback)

**Sources:** [lib/tabulator_midnight_override.css:1-17]()

## Color Scheme Integration

The theming system uses a carefully coordinated color palette that provides good contrast and readability while maintaining a consistent dark theme aesthetic.

### Color Hierarchy

```mermaid
graph TD
    subgraph "Color Values"
        DARKEST["#1b1e23<br/>Hover State"]
        DARKER["#23272d<br/>Even Rows"]  
        DARK["#33373d<br/>Standard Rows"]
        MEDIUM["#333<br/>Headers"]
        LIGHT["#cdd9e5<br/>Text"]
        WHITE["#fff<br/>Header Text"]
    end
    
    subgraph "Usage Context"
        INTERACTIVE["Interactive Elements"]
        CONTENT["Content Display"]
        CHROME["UI Chrome"]
    end
    
    DARKEST --> INTERACTIVE
    DARKER --> CONTENT
    DARK --> CONTENT
    MEDIUM --> CHROME
    LIGHT --> CONTENT
    WHITE --> CHROME
```

### Accessibility Considerations

The color scheme maintains adequate contrast ratios between text and background colors:
- Header text (`#fff`) on header background (`#333`) provides high contrast
- Row text (`#cdd9e5`) on row backgrounds (`#33373d`, `#23272d`) ensures readability
- Hover states provide clear visual feedback for interactive elements

**Sources:** [lib/tabulator_midnight_override.css:5-16]()

## CSS File Integration

The styling files integrate with the interactive web interface through a specific loading order that ensures proper cascade behavior.

```mermaid
sequenceDiagram
    participant Browser
    participant HTML as "index.html"
    participant Base as "tabulator_midnight.min.css"
    participant Override as "tabulator_midnight_override.css"
    participant Table as "Tabulator Instance"
    
    Browser->>HTML: Load page
    HTML->>Base: Load base theme
    HTML->>Override: Load custom overrides
    Base->>Table: Apply midnight theme
    Override->>Table: Apply color modifications
    Table->>Browser: Render styled table
```

The CSS files are loaded in sequence, with the override file loaded after the base theme to ensure custom styles take precedence in the CSS cascade. This approach allows for targeted modifications without requiring changes to the comprehensive base theme file.

**Sources:** [lib/tabulator_midnight.min.css:1-1](), [lib/tabulator_midnight_override.css:1-17]()

---

# Page: Development and Contribution

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [tools/jsstore.py](tools/jsstore.py)

</details>



This document provides guidance for developers and contributors working on the ida-plugins repository system. It covers development environment setup, data validation processes, contribution workflows, and build procedures for maintaining the plugin catalog.

For information about the plugin data structure and schema, see [Plugin Data Structure](#2.1). For details about the build tools and their usage, see [Build and Processing Tools](#4).

## Development Environment

The development environment centers around Python-based data processing tools and GitHub's collaborative workflow. The primary development interface uses the `jsstore.py` utility for data validation and format conversion.

```mermaid
graph TB
    subgraph "Development Tools"
        JSSTORE["jsstore.py<br/>Data validation & processing"]
        GENREADME["gen_readme.py<br/>Documentation generation"]
        READMEJS["readme_to_js.py<br/>Format conversion"]
    end
    
    subgraph "Data Sources"
        DATAJS["data.js<br/>Plugin catalog"]
        TEMPLATE["README-template.md<br/>Documentation template"]
    end
    
    subgraph "Development Outputs"
        README["README.md<br/>Generated documentation"]
        VALIDATION["Validation reports"]
    end
    
    JSSTORE --> VALIDATION
    JSSTORE --> GENREADME
    JSSTORE --> READMEJS
    DATAJS --> JSSTORE
    TEMPLATE --> GENREADME
    GENREADME --> README
    READMEJS --> DATAJS
    
    style JSSTORE fill:#e8f5e8
    style DATAJS fill:#fff3e0
```

**Development Tools and Data Validation Pipeline**

The core development workflow relies on the `EntryFormatter` class and validation functions in `jsstore.py` to ensure data consistency across the plugin catalog.

Sources: [tools/jsstore.py:30-55](), [tools/jsstore.py:57-78]()

## Plugin Data Structure and Validation

### Required Attributes

Plugin entries must conform to a strict schema defined by the `VALID_ATTRS` constant. Each plugin entry supports these attributes:

| Attribute | Description | Required |
|-----------|-------------|----------|
| `name` | Plugin display name | Yes |
| `url` | Primary plugin URL | Yes |
| `src` | Source code language | No |
| `cats` | Category classification | No |
| `last` | Last update date | No |
| `vers` | Version information | No |
| `desc` | Plugin description | No |

### Data Validation Process

The `check_attrs()` function validates all plugin entries against the schema:

```mermaid
flowchart TD
    INPUT["Plugin Entry"]
    VALIDATE["check_attrs()<br/>Validate against VALID_ATTRS"]
    ERROR["Raise Exception<br/>Unknown attributes"]
    FORMAT["EntryFormatter<br/>Consistent output formatting"]
    OUTPUT["Validated Plugin Data"]
    
    INPUT --> VALIDATE
    VALIDATE -->|"Invalid"| ERROR
    VALIDATE -->|"Valid"| FORMAT
    FORMAT --> OUTPUT
    
    style VALIDATE fill:#e8f5e8
    style ERROR fill:#ffcdd2
```

**Plugin Data Validation Workflow**

The validation process ensures data integrity by checking attribute names against the `VALID_ATTRS` set and providing consistent formatting through the `EntryFormatter` class.

Sources: [tools/jsstore.py:23-25](), [tools/jsstore.py:57-63](), [tools/jsstore.py:30-55]()

## Contribution Workflows

### Community Contribution Process

The repository accepts contributions through multiple channels, as outlined in the README:

1. **Pull Request Workflow**: Direct modifications to plugin data or documentation
2. **Issue Reporting**: Bug reports, missing plugins, or data corrections
3. **Email Communication**: Alternative to GitHub-based contributions

### Data Modification Guidelines

When adding or updating plugin entries, contributors must:

1. Follow the canonical sorting order implemented by `_info_key()`
2. Ensure all attributes conform to `VALID_ATTRS`
3. Use proper escaping for special characters in descriptions
4. Maintain consistent formatting through `EntryFormatter`

```mermaid
graph TB
    subgraph "Contribution Types"
        NEWPLUGIN["New Plugin Addition"]
        UPDATE["Plugin Data Update"]
        DOCS["Documentation Fix"]
        CATEGORY["Category Addition"]
    end
    
    subgraph "Validation Steps"
        SCHEMA["Schema Validation<br/>check_attrs()"]
        FORMAT["Format Validation<br/>EntryFormatter"]
        SORT["Canonical Ordering<br/>_info_key()"]
    end
    
    subgraph "Output Generation"
        DATAJS_OUT["Updated data.js"]
        README_OUT["Generated README.md"]
        WEB_OUT["Interactive Interface"]
    end
    
    NEWPLUGIN --> SCHEMA
    UPDATE --> SCHEMA
    DOCS --> SCHEMA
    CATEGORY --> SCHEMA
    
    SCHEMA --> FORMAT
    FORMAT --> SORT
    SORT --> DATAJS_OUT
    DATAJS_OUT --> README_OUT
    DATAJS_OUT --> WEB_OUT
    
    style SCHEMA fill:#e8f5e8
    style FORMAT fill:#e8f5e8
```

**Contribution Processing Pipeline**

Sources: [README.md:9-12](), [tools/jsstore.py:81-94]()

## Build and Testing Processes

### Data Processing Tools

The build system uses three primary Python utilities for data processing:

- **`jsstore.py`**: Core data validation and JavaScript/Python bridge
- **`gen_readme.py`**: Template-based README generation
- **`readme_to_js.py`**: Bidirectional format conversion

### Validation Commands

The `jsstore.py` module provides functions for validating plugin data:

- `load_plugins(js_file, check_attributes=True)`: Load and validate plugin data
- `check_attrs(plugins)`: Verify attribute schema compliance
- `print_plugins(plugins, file)`: Generate canonical JavaScript output

### Development File Relationships

```mermaid
graph TB
    subgraph "Source Files"
        DATAJS["data.js<br/>tabledata variable"]
        TEMPLATE_MD["README-template.md"]
    end
    
    subgraph "Processing Tools"
        JSSTORE_PY["jsstore.py<br/>load_plugins()<br/>check_attrs()<br/>print_plugins()"]
        GENREADME_PY["gen_readme.py"]
        READMEJS_PY["readme_to_js.py"]
    end
    
    subgraph "Generated Files"
        README_MD["README.md<br/>Static plugin list"]
        VALIDATED_JS["Validated data.js"]
    end
    
    subgraph "External Dependencies"
        DEMJSON["demjson library<br/>JavaScript parsing"]
    end
    
    DATAJS -->|"load_plugins()"| JSSTORE_PY
    JSSTORE_PY -->|"check_attrs()"| VALIDATED_JS
    JSSTORE_PY -->|"print_plugins()"| VALIDATED_JS
    TEMPLATE_MD --> GENREADME_PY
    VALIDATED_JS --> GENREADME_PY
    GENREADME_PY --> README_MD
    README_MD --> READMEJS_PY
    READMEJS_PY --> DATAJS
    
    DEMJSON --> JSSTORE_PY
    
    style JSSTORE_PY fill:#e8f5e8
    style VALIDATED_JS fill:#fff3e0
```

**Development File Dependencies and Processing Flow**

Sources: [tools/jsstore.py:66-78](), [tools/jsstore.py:87-94](), [tools/jsstore.py:10]()

## Code Quality and Maintenance

### Attribute Management

The system maintains strict attribute validation through the `VALID_ATTRS` constant. Any modifications to the plugin schema require updating this set:

```python
VALID_ATTRS = {
    ATTR_NAME, ATTR_URL, ATTR_SRC, ATTR_CATS, ATTR_LAST, ATTR_VERS, ATTR_DESC
}
```

### Canonical Formatting

The `EntryFormatter` class ensures consistent output formatting with proper escaping and attribute ordering. Key formatting features include:

- Automatic escaping of special characters in descriptions
- Consistent attribute ordering in JavaScript output
- Proper handling of optional attributes

### Sorting and Organization

Plugin entries are sorted using the `_info_key()` function, which creates normalized sorting keys by:
- Converting names to lowercase
- Removing spaces, hyphens, and underscores
- Ensuring consistent alphabetical ordering

Sources: [tools/jsstore.py:23-25](), [tools/jsstore.py:30-55](), [tools/jsstore.py:81-84]()

## License and Legal Considerations

The repository operates under the MIT License, allowing broad usage and contribution rights. Contributors should ensure their submissions comply with the open-source licensing terms.

Sources: [LICENSE:1-21]()
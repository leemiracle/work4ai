<!-- source: DeepWiki mcp.deepwiki.com · repo vmallet/ida-plugins · page 2 Core Data System · fetched 2026-11-16 -->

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


<!-- source: DeepWiki mcp.deepwiki.com · repo vmallet/ida-plugins · page 4 Build and Processing Tools · fetched 2026-11-16 -->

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


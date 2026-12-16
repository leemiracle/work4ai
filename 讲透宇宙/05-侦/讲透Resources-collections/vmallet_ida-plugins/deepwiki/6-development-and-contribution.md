<!-- source: DeepWiki mcp.deepwiki.com · repo vmallet/ida-plugins · page 6 Development and Contribution · fetched 2026-11-16 -->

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
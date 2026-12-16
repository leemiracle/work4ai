<!-- source: DeepWiki mcp.deepwiki.com · repo polymorf/findcrypt-yara · page 6 Development and Contribution · fetched 2026-11-16 -->

# Development and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [findcrypt3.py](findcrypt3.py)
- [findcrypt3.rules](findcrypt3.rules)

</details>



This document provides technical guidance for developers who want to contribute to or extend the findcrypt-yara plugin. It covers the plugin's internal architecture, development workflows, and contribution guidelines.

For information about using the plugin as an end user, see [User Guide](#5). For details about the cryptographic detection rules themselves, see [Cryptographic Detection Rules](#4).

## Plugin Architecture Overview

The findcrypt-yara plugin follows a modular architecture that integrates tightly with IDA Pro's plugin framework while leveraging YARA's pattern matching capabilities.

### Core Components Architecture

```mermaid
graph TB
    subgraph "IDA Pro Integration Layer"
        A[Findcrypt_Plugin_t] --> B[Kp_Menu_Context]
        A --> C[Searcher]
        B --> C
    end
    
    subgraph "Search Engine"
        D[search] --> E[_get_memory]
        D --> F[get_rules_files]
        D --> G[yarasearch]
        E --> H["ida_bytes.get_bytes"]
        F --> I["yara.compile"]
        G --> J["rules.match"]
    end
    
    subgraph "Address Translation"
        K[toVirtualAddress] --> L["segment mapping"]
        G --> K
    end
    
    subgraph "Results Management"
        M[YaraSearchResultChooser] --> N["idaapi.Choose"]
        G --> M
        M --> O["idc.jumpto"]
        G --> P["idaapi.set_name"]
    end
    
    A --> D
    C --> D
```

Sources: [findcrypt3.py:113-147](), [findcrypt3.py:17-64](), [findcrypt3.py:70-108](), [findcrypt3.py:178-184]()

### Data Flow Architecture

```mermaid
graph LR
    subgraph "Input Processing"
        A["User Trigger"] --> B["Searcher.activate"]
        B --> C["Findcrypt_Plugin_t.search"]
    end
    
    subgraph "Memory Extraction"
        C --> D["_get_memory"]
        D --> E["idautils.Segments"]
        D --> F["ida_bytes.get_bytes"]
        E --> G["segment_offsets"]
        F --> H["memory_buffer"]
    end
    
    subgraph "Rule Processing"
        C --> I["get_rules_files"]
        I --> J["YARARULES_CFGFILE"]
        I --> K["user_directory/*.rules"]
        J --> L["yara.compile"]
        K --> L
    end
    
    subgraph "Pattern Matching"
        L --> M["compiled_rules"]
        H --> N["rules.match"]
        M --> N
        N --> O["match_results"]
    end
    
    subgraph "Result Processing"
        O --> P["yarasearch"]
        G --> Q["toVirtualAddress"]
        P --> Q
        P --> R["idaapi.set_name"]
        P --> S["YaraSearchResultChooser"]
    end
```

Sources: [findcrypt3.py:178-184](), [findcrypt3.py:214-224](), [findcrypt3.py:170-175](), [findcrypt3.py:185-212]()

## Core Plugin Components

### Plugin Registration and Lifecycle

The plugin entry point is managed through the `Findcrypt_Plugin_t` class which inherits from `idaapi.plugin_t`:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `Findcrypt_Plugin_t` | Main plugin controller | `init()`, `term()`, `run()` |
| `Searcher` | Action handler for menu/hotkey | `activate()` |
| `Kp_Menu_Context` | Base class for menu integration | `register()`, `unregister()` |

The plugin initialization process at [findcrypt3.py:120-147]() handles:
- Menu registration via `idaapi.register_action()`
- Hotkey binding (`Ctrl-Alt-F`)
- User directory setup via `get_user_directory()`

Sources: [findcrypt3.py:113-151](), [findcrypt3.py:17-64]()

### Memory Extraction Engine

The `_get_memory()` method at [findcrypt3.py:214-224]() implements the critical functionality of extracting binary data from IDA's database:

```mermaid
graph TB
    A["_get_memory()"] --> B["idautils.Segments()"]
    B --> C["segment_starts list"]
    C --> D["For each segment"]
    D --> E["idc.get_segm_attr(SEGATTR_END)"]
    D --> F["ida_bytes.get_bytes(start, size)"]
    E --> G["segment boundaries"]
    F --> H["segment data"]
    G --> I["offset mapping (start, buffer_start, buffer_end)"]
    H --> I
    I --> J["consolidated memory buffer"]
    I --> K["segment offset table"]
```

This creates a linear memory representation that YARA can process while maintaining address translation capabilities.

Sources: [findcrypt3.py:214-224]()

### Address Translation System

The `toVirtualAddress()` method at [findcrypt3.py:153-158]() converts YARA's linear buffer offsets back to IDA virtual addresses:

```python
# Pseudocode representation
for seg in segments:
    if seg[buffer_start] <= offset < seg[buffer_end]:
        return seg[virtual_start] + (offset - seg[buffer_start])
```

This mapping is essential for:
- Setting symbol names via `idaapi.set_name()`
- Navigation via `idc.jumpto()`
- Displaying meaningful addresses in results

Sources: [findcrypt3.py:153-158](), [findcrypt3.py:206-209](), [findcrypt3.py:96]()

## Extension Points

### Adding Custom YARA Rules

The plugin supports rule extension through two mechanisms:

1. **Global Rules**: Modify [findcrypt3.rules]() directly
2. **User Rules**: Place `.rules` files in the user directory returned by `get_user_directory()`

The rule loading logic at [findcrypt3.py:170-175]() scans both locations:

```python
# Rule discovery pattern
rules_filepaths = {"global": YARARULES_CFGFILE}
for fpath in glob.glob(os.path.join(self.user_directory, "*.rules")):
    name = os.path.basename(fpath)
    rules_filepaths.update({name: fpath})
```

Sources: [findcrypt3.py:170-175](), [findcrypt3.py:161-167]()

### Custom Result Processing

The `yarasearch()` method at [findcrypt3.py:185-212]() processes YARA matches and can be extended to:
- Apply custom naming conventions
- Filter specific match types
- Add metadata extraction
- Implement custom result formatting

Key extension points include:
- API name extraction for `_API` suffixed rules at [findcrypt3.py:193-197]()
- Symbol naming logic at [findcrypt3.py:206-209]()
- Result data formatting at [findcrypt3.py:198-205]()

Sources: [findcrypt3.py:185-212]()

### UI Component Extensions

The `YaraSearchResultChooser` class at [findcrypt3.py:70-108]() extends `idaapi.Choose` and provides these customization points:

| Method | Purpose | Extension Use Case |
|--------|---------|-------------------|
| `OnGetLine()` | Format display columns | Custom data presentation |
| `OnSelectLine()` | Handle selection events | Additional navigation actions |
| `OnClose()` | Cleanup on dialog close | Resource management |

Sources: [findcrypt3.py:70-108]()

## Development Workflow

### Setting Up Development Environment

1. **Prerequisites**:
   - IDA Pro with Python support
   - `yara-python` package installed
   - Write access to IDA's plugins directory

2. **Plugin Installation**:
   - Copy `findcrypt3.py` to IDA's plugins directory
   - Copy `findcrypt3.rules` to the same location
   - Restart IDA Pro

3. **User Directory Structure**:
   ```
   %IDAUSER%/plugins/findcrypt-yara/
   ├── custom_crypto.rules
   ├── proprietary_libs.rules
   └── experimental.rules
   ```

Sources: [findcrypt3.py:161-167](), [findcrypt3.py:14]()

### Testing and Validation

#### Rule Testing

New YARA rules should be validated against known samples:

```mermaid
graph LR
    A["New YARA Rule"] --> B["Test Binaries"]
    B --> C["Expected Matches"]
    B --> D["False Positive Check"]
    C --> E["Validation Results"]
    D --> E
    E --> F["Rule Refinement"]
    F --> A
```

#### Integration Testing

Test the complete plugin workflow:
1. Memory extraction accuracy across different architectures
2. Address translation correctness
3. Symbol naming collision handling
4. Performance with large binaries

Sources: [findcrypt3.py:178-224]()

## Contribution Guidelines

### Code Style and Standards

The plugin follows these conventions:
- Python 3 compatibility
- IDA Pro API best practices
- Exception handling for robustness
- Minimal external dependencies

### Rule Contribution Process

1. **Rule Development**:
   - Use descriptive rule names following existing patterns
   - Include comprehensive metadata (author, date, description)
   - Test against multiple architectures if applicable

2. **Documentation**:
   - Document detection purpose and methodology
   - Include references for cryptographic constants
   - Provide sample binaries when possible

3. **Quality Assurance**:
   - Minimize false positives
   - Ensure rule specificity
   - Validate against diverse binary formats

Sources: [findcrypt3.rules:1-1574]()

### Core Plugin Modifications

For modifications to the core plugin functionality:

1. **Backward Compatibility**: Maintain existing API contracts
2. **Error Handling**: Implement robust exception handling
3. **Performance**: Consider impact on large binary analysis
4. **Documentation**: Update relevant wiki sections

### Licensing and Attribution

All contributions must comply with the BSD 3-Clause License terms outlined in [LICENSE:1-30](). Contributors should:
- Retain existing copyright notices
- Add appropriate attribution for new functionality
- Ensure contributed code is compatible with the existing license

Sources: [LICENSE:1-30]()

## Advanced Development Topics

### Performance Optimization

Critical performance considerations:
- Memory usage during `_get_memory()` operation
- YARA rule compilation overhead
- Large result set handling in `YaraSearchResultChooser`

### Cross-Platform Compatibility

The plugin supports multiple platforms through:
- Platform-specific user directory resolution
- Endianness-aware rule development
- Architecture-independent address handling

### Integration with Other Tools

Extension opportunities include:
- Export functionality for results
- Integration with external cryptographic databases
- API endpoints for programmatic access

Sources: [findcrypt3.py:161-167](), [findcrypt3.py:214-224](), [findcrypt3.py:70-108]()

---


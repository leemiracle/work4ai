<!-- source: DeepWiki mcp.deepwiki.com · repo cert-ee/cuckoo3 · page 5 Configuration · fetched 2026-11-16 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/cuckoo/common/config.py](common/cuckoo/common/config.py)
- [common/cuckoo/common/safelist.py](common/cuckoo/common/safelist.py)
- [core/cuckoo/__init__.py](core/cuckoo/__init__.py)
- [core/cuckoo/clean.py](core/cuckoo/clean.py)
- [core/cuckoo/data/dbmigrations/taskqueuedb/env.py](core/cuckoo/data/dbmigrations/taskqueuedb/env.py)
- [core/cuckoo/scripts/cleanup.py](core/cuckoo/scripts/cleanup.py)
- [core/cuckoo/scripts/migrate.py](core/cuckoo/scripts/migrate.py)
- [core/cuckoo/scripts/safelist.py](core/cuckoo/scripts/safelist.py)
- [core/cuckoo/taskqueue.py](core/cuckoo/taskqueue.py)
- [processing/cuckoo/processing/data/conftemplates/intelmq.yaml.jinja2](processing/cuckoo/processing/data/conftemplates/intelmq.yaml.jinja2)

</details>



This page provides an overview of Cuckoo3's configuration system, including the type-safe configuration loading framework, YAML-based configuration files, and template rendering mechanisms. This covers the foundational configuration infrastructure used throughout the system.

For specific configuration categories, see [Core Configuration](#5.1), [Machinery Configuration](#5.2), [Processing Configuration](#5.3), and [External Integrations Configuration](#5.4).

## Configuration Architecture Overview

Cuckoo3 uses a sophisticated type-safe configuration system built around TypeLoader classes that provide validation, type conversion, and constraint checking for configuration values. The system supports YAML configuration files with Jinja2 templating and maintains a runtime cache for efficient access.

```mermaid
graph TB
    subgraph "Configuration Files"
        YAMLFiles["YAML Config Files<br/>• cuckoo.yaml<br/>• machinery.yaml<br/>• processing modules<br/>• external integrations"]
        Templates["Jinja2 Templates<br/>• .jinja2 files<br/>• Variable substitution<br/>• Conditional rendering"]
    end
    
    subgraph "TypeLoader System"
        TypeLoader["TypeLoader Base Class<br/>• Value validation<br/>• Type conversion<br/>• Constraint checking"]
        StringLoader["String TypeLoader<br/>• String validation<br/>• Case conversion<br/>• Empty value handling"]
        IntLoader["Int TypeLoader<br/>• Integer parsing<br/>• Min/max constraints<br/>• Type checking"]
        PathLoader["FilePath/DirectoryPath<br/>• Path validation<br/>• Existence checking<br/>• Permission verification"]
        ContainerLoader["List/Dict TypeLoaders<br/>• Nested validation<br/>• Element type checking<br/>• Container constraints"]
    end
    
    subgraph "Configuration Engine"
        ConfigReader["read_config_raw()<br/>• YAML parsing<br/>• File validation<br/>• Error handling"]
        ConfigLoader["load_config()<br/>• TypeLoader instantiation<br/>• Constraint validation<br/>• Cache population"]
        ConfigCache["_cache dictionary<br/>• Runtime storage<br/>• Package organization<br/>• Fast access"]
    end
    
    subgraph "Access Interface"
        CfgFunction["cfg() function<br/>• Cache lookup<br/>• Lazy loading<br/>• Dot notation access"]
        LoadValues["load_values()<br/>• Recursive loading<br/>• Constraint checking<br/>• Error aggregation"]
    end
    
    YAMLFiles --> ConfigReader
    Templates --> ConfigReader
    ConfigReader --> ConfigLoader
    ConfigLoader --> TypeLoader
    TypeLoader --> StringLoader
    TypeLoader --> IntLoader  
    TypeLoader --> PathLoader
    TypeLoader --> ContainerLoader
    ConfigLoader --> LoadValues
    LoadValues --> ConfigCache
    ConfigCache --> CfgFunction
```

**Sources:** [common/cuckoo/common/config.py:1-818]()

## TypeLoader Class Hierarchy

The TypeLoader system provides a comprehensive type validation framework where each configuration value type has a dedicated loader class with specific validation rules and constraints.

```mermaid
classDiagram
    class TypeLoader {
        +value: Any
        +required: bool
        +allow_empty: bool
        +sensitive: bool
        +default: Any
        +parse(value) Any
        +constraints(value) void
        +check_constraints(value) void
        +yaml_value: Any
        +usable_value: Any
    }
    
    class String {
        +to_lower: bool
        +parse(value) str
        +constraints(value) void
        +is_empty(value) bool
    }
    
    class Int {
        +min_value: int
        +max_value: int
        +parse(value) int
        +constraints(value) void
    }
    
    class FilePath {
        +must_exist: bool
        +readable: bool
        +writable: bool
        +executable: bool
        +_exists_check(path) bool
        +constraints(value) void
    }
    
    class DirectoryPath {
        +_exists_check(path) bool
    }
    
    class Boolean {
        +parse(value) bool
        +constraints(value) void
    }
    
    class HTTPUrl {
        +constraints(value) void
    }
    
    class List {
        +element_class: TypeLoader
        +IS_CONTAINER: bool
        +parse(value) list
        +constraints(value) void
        +usable_value: list
    }
    
    class Dict {
        +element_class: TypeLoader
        +parse(value) dict
        +constraints(value) void
        +usable_value: dict
    }
    
    class NetworkInterface {
        +must_exist: bool
        +must_be_up: bool
        +constraints(value) void
    }
    
    TypeLoader <|-- String
    TypeLoader <|-- Int
    TypeLoader <|-- Boolean
    String <|-- FilePath
    String <|-- HTTPUrl
    String <|-- NetworkInterface
    FilePath <|-- DirectoryPath
    TypeLoader <|-- List
    TypeLoader <|-- Dict
```

**Sources:** [common/cuckoo/common/config.py:46-463]()

## Configuration Loading Process

The configuration loading process involves multiple stages of validation, type conversion, and caching to ensure type-safe access to configuration values throughout the system.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant CfgFunc as "cfg() Function"
    participant Cache as "Configuration Cache"
    participant Loader as "load_config()"
    participant Reader as "read_config_raw()"
    participant TypeLoaders as "TypeLoader Classes"
    participant YAML as "YAML Files"
    
    App->>CfgFunc: cfg("file.yaml", "key1", "key2")
    CfgFunc->>Cache: Check cached values
    
    alt Cache Miss
        CfgFunc->>Loader: load_config(filepath, subpkg)
        Loader->>Reader: read_config_raw(filepath)
        Reader->>YAML: Read and parse YAML
        YAML-->>Reader: Raw configuration dict
        Reader-->>Loader: Parsed YAML data
        
        Loader->>TypeLoaders: get_conf_typeloaders(package)
        TypeLoaders-->>Loader: TypeLoader definitions
        
        loop For each config key
            Loader->>TypeLoaders: parse(raw_value)
            TypeLoaders->>TypeLoaders: check_constraints(parsed_value)
            TypeLoaders-->>Loader: Validated value
        end
        
        Loader->>Cache: _dump_to_cache(values, filename, subpkg)
        Cache-->>CfgFunc: Cached values
    else Cache Hit
        Cache-->>CfgFunc: Retrieved values
    end
    
    CfgFunc->>CfgFunc: Navigate key path
    CfgFunc-->>App: Configuration value
```

**Sources:** [common/cuckoo/common/config.py:623-667](), [common/cuckoo/common/config.py:700-746](), [common/cuckoo/common/config.py:748-817]()

## Configuration File Structure

Cuckoo3 uses YAML configuration files organized by functional area. Each configuration file follows a consistent structure with TypeLoader definitions that specify validation rules and constraints.

| Configuration Area | File Pattern | Purpose |
|-------------------|--------------|---------|
| Core System | `cuckoo.yaml` | Main system settings, database, logging |
| Machinery | `machinery.yaml` | VM management, hypervisor configuration |
| Processing Modules | `{module}.yaml` | Analysis processing configuration |
| External Integrations | `{service}.yaml` | MISP, IntelMQ, Elasticsearch settings |

### Configuration Value Types

The TypeLoader system supports these configuration value types:

| TypeLoader Class | Purpose | Constraints |
|-----------------|---------|-------------|
| `String` | Text values | Length, case conversion, emptiness |
| `Int` | Integer values | Min/max bounds, type validation |
| `Boolean` | True/false values | Boolean parsing with multiple formats |
| `FilePath` | File system paths | Existence, permissions, readability |
| `DirectoryPath` | Directory paths | Directory existence and permissions |
| `HTTPUrl` | HTTP/HTTPS URLs | Protocol validation, format checking |
| `NetworkInterface` | Network interfaces | Interface existence and status |
| `List` | Array values | Element type validation, emptiness |
| `Dict` | Key-value pairs | Value type validation, nested structures |

**Sources:** [common/cuckoo/common/config.py:101-463]()

## Template System

The configuration system includes Jinja2 template support for dynamic configuration generation, allowing conditional content and variable substitution in configuration files.

```mermaid
graph LR
    subgraph "Template Processing"
        Template["Configuration Template<br/>• .jinja2 extension<br/>• Variable placeholders<br/>• Conditional blocks"]
        Variables["Template Variables<br/>• TypeLoader values<br/>• System information<br/>• Dynamic content"]
        Renderer["render_config_from_dict()<br/>• Jinja2 processing<br/>• Variable substitution<br/>• Template validation"]
        Output["Generated Config<br/>• .yaml output<br/>• Resolved values<br/>• Ready for loading"]
    end
    
    Template --> Renderer
    Variables --> Renderer
    Renderer --> Output
```

The template rendering functions provide safe configuration generation:

- `render_config_from_typeloaders()` - Renders templates using TypeLoader values
- `render_config_from_dict()` - Renders templates using dictionary values  
- `typeloaders_to_templatedict()` - Converts TypeLoaders to template-safe dictionaries

**Sources:** [common/cuckoo/common/config.py:575-621](), [processing/cuckoo/processing/data/conftemplates/intelmq.yaml.jinja2:1-51]()

## Validation and Error Handling

The configuration system provides comprehensive error handling with specific exception types for different validation failures.

### Configuration Exception Hierarchy

```mermaid
classDiagram
    class ConfigurationError {
        +message: str
    }
    
    class ConfigurationIncompleteError {
        +message: str
    }
    
    class MissingValueError {
        +message: str
    }
    
    class IncorrectTypeError {
        +message: str
    }
    
    class ConstraintViolationError {
        +message: str
    }
    
    class MissingConfigurationFileError {
        +message: str
    }
    
    ConfigurationError <|-- ConfigurationIncompleteError
    ConfigurationError <|-- MissingValueError
    ConfigurationError <|-- IncorrectTypeError
    ConfigurationError <|-- ConstraintViolationError
    ConfigurationError <|-- MissingConfigurationFileError
```

### Validation Process

The validation process occurs at multiple levels:

1. **File Level** - YAML syntax validation and file existence
2. **Structure Level** - Required keys and section validation  
3. **Type Level** - Value parsing and type conversion
4. **Constraint Level** - Business rule and constraint checking

Each TypeLoader implements specific validation logic in its `constraints()` method, which is called during the configuration loading process to ensure all values meet their requirements.

**Sources:** [common/cuckoo/common/config.py:16-37](), [common/cuckoo/common/config.py:85-98]()

---


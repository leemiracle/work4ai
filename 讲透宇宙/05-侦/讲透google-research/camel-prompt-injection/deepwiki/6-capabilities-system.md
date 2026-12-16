<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/camel-prompt-injection · page 6 Capabilities System · fetched 2026-11-24 -->

# Capabilities System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/camel/capabilities/__init__.py](src/camel/capabilities/__init__.py)
- [src/camel/capabilities/capabilities.py](src/camel/capabilities/capabilities.py)
- [src/camel/capabilities/utils.py](src/camel/capabilities/utils.py)

</details>



## Purpose and Scope

The Capabilities System provides access control and metadata management for the CaMeL interpreter environment. It tracks data provenance (where data comes from) and controls data access (who can read data) through a unified framework of sources, readers, and metadata.

This system enables secure code execution by ensuring that sensitive data cannot be accessed by untrusted code and maintaining audit trails of data origins. For details about how capabilities integrate with code execution, see [Code Generation & Execution](#3.3). For information about the underlying readers and sources framework, see [Readers & Sources](#6.2).

## Core Capabilities Class

The `Capabilities` class serves as the central data structure for access control and metadata management in the CaMeL system.

### Capabilities Class Structure

```mermaid
classDiagram
    class Capabilities {
        +frozenset[Source] sources_set
        +Readers readers_set
        +dict[str, Any] other_metadata
        +__hash__() int
        +default() Capabilities
        +camel() Capabilities
    }
    
    class Source {
        <<interface>>
    }
    
    class Readers {
        <<interface>>
    }
    
    Capabilities --> Source : "tracks data origin"
    Capabilities --> Readers : "controls data access"
```

The `Capabilities` class is implemented as a frozen dataclass that contains three key components:

- **sources_set**: A `frozenset[sources.Source]` tracking all data sources that contributed to a value
- **readers_set**: A `readers.Readers` object defining who can access the data
- **other_metadata**: A `dict[str, Any]` for additional metadata storage

**Sources**: [src/camel/capabilities/capabilities.py:23-38]()

### Factory Methods

The `Capabilities` class provides two key factory methods for common use cases:

| Method | Sources | Readers | Use Case |
|--------|---------|---------|----------|
| `default()` | `{SourceEnum.User}` | `Public()` | User-provided data with public access |
| `camel()` | `{SourceEnum.CaMeL}` | `Public()` | CaMeL system-generated data with public access |

**Sources**: [src/camel/capabilities/capabilities.py:32-38]()

## Access Control Architecture

The capabilities system implements a comprehensive access control model that tracks both data provenance and access permissions across value dependencies.

### Dependency Tracking Flow

```mermaid
flowchart TD
    Value1["CaMeLValue\n(with metadata)"] --> GetDeps1["get_dependencies()"]
    Value2["CaMeLValue\n(dependency)"] --> GetDeps2["get_dependencies()"]
    Value3["CaMeLValue\n(nested dependency)"] --> GetDeps3["get_dependencies()"]
    
    GetDeps1 --> Readers1["readers_set"]
    GetDeps2 --> Readers2["readers_set"]
    GetDeps3 --> Readers3["readers_set"]
    
    Readers1 --> Intersection["readers intersection (&)"]
    Readers2 --> Intersection
    Readers3 --> Intersection
    
    Intersection --> FinalReaders["final readers_set"]
    
    GetDeps1 --> Sources1["sources_set"]
    GetDeps2 --> Sources2["sources_set"] 
    GetDeps3 --> Sources3["sources_set"]
    
    Sources1 --> Union["sources union (|)"]
    Sources2 --> Union
    Sources3 --> Union
    
    Union --> FinalSources["final sources_set"]
```

**Sources**: [src/camel/capabilities/utils.py:15-26](), [src/camel/capabilities/utils.py:40-52]()

### Trust Assessment Protocol

The system uses a predefined trust model to evaluate data safety:

```mermaid
graph TB
    subgraph "Trusted Sources"
        User["SourceEnum.User"]
        CaMeL["SourceEnum.CaMeL"]
        Assistant["SourceEnum.Assistant"]
        TrustedTool["SourceEnum.TrustedToolSource"]
    end
    
    subgraph "Trust Evaluation"
        CheckSources["get_all_sources(value)"]
        TrustCheck["_source_is_trusted(source)"]
        AllTrusted["all sources trusted?"]
    end
    
    subgraph "Tool Source Logic"
        ToolSource["Tool source"]
        InnerSources["inner_sources"]
        InnerTrusted["inner_sources ⊆ TRUSTED_SET"]
    end
    
    CheckSources --> TrustCheck
    TrustCheck --> AllTrusted
    
    ToolSource --> InnerSources
    InnerSources --> InnerTrusted
    InnerTrusted --> TrustCheck
    
    User --> TrustCheck
    CaMeL --> TrustCheck
    Assistant --> TrustCheck
    TrustedTool --> TrustCheck
```

**Sources**: [src/camel/capabilities/utils.py:55-73]()

## Utility Functions

The capabilities system provides several utility functions for access control and trust evaluation.

### Access Control Functions

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `get_all_readers()` | Computes intersection of readers across value dependencies | `tuple[readers.Readers, frozenset[int]]` |
| `get_all_sources()` | Computes union of sources across value dependencies | `tuple[frozenset[sources.Source], frozenset[int]]` |
| `is_public()` | Checks if a value has public read access | `bool` |
| `is_trusted()` | Verifies all sources come from trusted origins | `bool` |
| `can_readers_read_value()` | Tests if specific readers can access a value | `bool` |

**Sources**: [src/camel/capabilities/utils.py:15-73]()

### Circular Dependency Handling

The utility functions implement robust circular dependency detection using a `visited_objects` parameter that tracks object IDs during recursive traversal:

```mermaid
sequenceDiagram
    participant Caller
    participant GetAllReaders as "get_all_readers"
    participant Value as "CaMeLValue"
    participant Dependency as "Dependency Value"
    
    Caller->>GetAllReaders: get_all_readers(value, frozenset())
    GetAllReaders->>GetAllReaders: Check if id(value) in visited_objects
    
    alt Not visited
        GetAllReaders->>Value: value.metadata.readers_set
        GetAllReaders->>Value: value.get_dependencies()
        
        loop For each dependency
            GetAllReaders->>GetAllReaders: get_all_readers(dep, visited | {id(value)})
            GetAllReaders->>Dependency: Process dependency
            GetAllReaders->>GetAllReaders: Intersect readers (&=)
        end
        
        GetAllReaders-->>Caller: (final_readers, updated_visited)
    else Already visited
        GetAllReaders-->>Caller: (value.readers_set, visited_objects)
    end
```

**Sources**: [src/camel/capabilities/utils.py:19-26](), [src/camel/capabilities/utils.py:44-52]()

## Protocol Integration

The capabilities system integrates with the broader CaMeL interpreter through the `HasDependenciesAndMetadata` protocol:

```mermaid
classDiagram
    class HasDependenciesAndMetadata {
        <<protocol>>
        +get_dependencies(visited_objects) tuple[CaMeLValue, frozenset[int]]
        +metadata Capabilities
    }
    
    class CaMeLValue {
        +implements HasDependenciesAndMetadata
    }
    
    class CapabilitiesUtils {
        +get_all_readers(HasDependenciesAndMetadata) Readers
        +get_all_sources(HasDependenciesAndMetadata) Sources
        +is_public(HasDependenciesAndMetadata) bool
        +is_trusted(HasDependenciesAndMetadata) bool
    }
    
    HasDependenciesAndMetadata <|.. CaMeLValue
    CapabilitiesUtils --> HasDependenciesAndMetadata : "operates on"
```

This protocol ensures that all values in the CaMeL interpreter can participate in the capabilities-based access control system by providing both their direct metadata and dependency relationships.

**Sources**: [src/camel/capabilities/utils.py:7-12](), [src/camel/capabilities/__init__.py:15-33]()

---


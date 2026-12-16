<!-- source: DeepWiki mcp.deepwiki.com · repo gaasedelen/lighthouse · page 3 Core Engine · fetched 2026-11-16 -->

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/lighthouse/coverage.py](plugins/lighthouse/coverage.py)
- [plugins/lighthouse/director.py](plugins/lighthouse/director.py)
- [plugins/lighthouse/exceptions.py](plugins/lighthouse/exceptions.py)
- [plugins/lighthouse/metadata.py](plugins/lighthouse/metadata.py)
- [plugins/lighthouse/painting/painter.py](plugins/lighthouse/painting/painter.py)

</details>



The Core Engine is the central component of Lighthouse that manages code coverage data, maps it to the disassembler's database, and enables operations like coverage composition and visualization. It provides the foundation that enables Lighthouse to function as a code coverage explorer for both IDA Pro and Binary Ninja.

For information about how the core engine integrates with specific disassemblers, see [Disassembler Integration](#4). For details on collecting coverage data, see [Coverage Collection](#5).

## Architecture Overview

The Core Engine consists of four primary components that work together to provide Lighthouse's functionality:

1. **CoverageDirector** - The "brain" of Lighthouse that manages all loaded coverage data
2. **DatabaseMetadata** - A cache of the disassembler's database structure
3. **DatabaseCoverage** - Maps raw coverage data onto the database structure
4. **DatabasePainter** - Visualizes coverage in the disassembler views

### Core Engine Component Diagram

```mermaid
flowchart TB
    subgraph "Core Engine"
        Director["CoverageDirector"]
        Metadata["DatabaseMetadata"]
        Coverage["DatabaseCoverage"]
        Painter["DatabasePainter"]
        
        Director -- "maintains" --> Metadata
        Director -- "creates/manages" --> Coverage
        Director -- "signals changes" --> Painter
        Coverage -- "maps using" --> Metadata
        Painter -- "visualizes" --> Coverage
    end
    
    subgraph "External Components"
        CoverageFile["Coverage Files"]
        Disassembler["Disassembler API"]
        UI["UI Components"]
    end
    
    CoverageFile -- "loaded by" --> Director
    Disassembler -- "provides database info" --> Metadata
    Painter -- "paints using" --> Disassembler
    Director -- "notifies" --> UI
```

Sources: [plugins/lighthouse/director.py:42-235](), [plugins/lighthouse/metadata.py:63-150](), [plugins/lighthouse/coverage.py:39-109](), [plugins/lighthouse/painting/painter.py:12-116]()

## Coverage Director

The CoverageDirector is the central manager of all coverage-related functionality in Lighthouse. It loads coverage files, creates mappings between coverage data and the database structure, and provides interfaces for other components to access and manipulate coverage data.

### Key Responsibilities

- Loading and parsing coverage files
- Mapping coverage data to database structures
- Managing multiple coverage sets and their composition
- Maintaining an aggregate view of all coverage
- Providing callback mechanisms for notifying UI components of changes

### Coverage Management Flow

```mermaid
sequenceDiagram
    participant User
    participant Director as CoverageDirector
    participant Reader as CoverageReader
    participant Metadata as DatabaseMetadata
    participant Coverage as DatabaseCoverage
    
    User->>Director: Load coverage file
    Director->>Reader: Parse file
    Reader-->>Director: Return raw coverage data
    Director->>Director: Extract module coverage
    Director->>Coverage: Create new coverage mapping
    Coverage->>Metadata: Map coverage using metadata
    Coverage-->>Director: Return mapped coverage
    Director->>Director: Update aggregate coverage
    Director-->>User: Notify UI components
```

Sources: [plugins/lighthouse/director.py:434-517](), [plugins/lighthouse/director.py:521-620]()

### Coverage Director Data Model

The CoverageDirector maintains several important data structures:

```mermaid
classDiagram
    class CoverageDirector {
        +metadata: DatabaseMetadata
        +coverage_name: String
        +_database_coverage: OrderedDict
        +_special_coverage: OrderedDict
        +owners: Dict~address, Set~filepath~~
        +_alias2name: Dict
        +_name2alias: Dict
        +load_coverage_files()
        +select_coverage()
        +create_coverage()
        +delete_coverage()
        +add_composition()
    }
    
    class DatabaseCoverage {
        +name: String
        +filepath: String
        +nodes: Dict~address, NodeCoverage~
        +functions: Dict~address, FunctionCoverage~
        +data: Dict~address, count~
        +coverage: Set~address~
    }
    
    CoverageDirector "1" --> "many" DatabaseCoverage: manages
```

Sources: [plugins/lighthouse/director.py:53-170](), [plugins/lighthouse/coverage.py:39-83]()

### Coverage Composition

One of the most powerful features of Lighthouse is the ability to compose coverage sets using logical operations (AND, OR, SUB, XOR). This allows researchers to explore relationships between different coverage sets, such as finding code executed in one test but not another.

The CoverageDirector processes coverage composition requests asynchronously:

```mermaid
flowchart TD
    A["User Input (A|B)&C"] --> Parser["CompositionParser"]
    Parser --> AST["Abstract Syntax Tree"]
    AST --> Queue["AST Queue"]
    Queue --> Worker["Composition Worker Thread"]
    Worker --> Evaluate["Evaluate Expression"]
    Evaluate --> Result["New Coverage Set"]
    Result --> Notify["Notify UI Components"]
```

Sources: [plugins/lighthouse/director.py:184-192](), [plugins/lighthouse/director.py:753-848]()

## Database Metadata

The DatabaseMetadata component creates and maintains a cache of the disassembler's database structure. This cached representation allows Lighthouse to operate independently of the disassembler API for most operations, which significantly improves performance, especially for coverage mapping and composition.

### Metadata Structure

```mermaid
classDiagram
    class DatabaseMetadata {
        +filename: String
        +imagebase: Address
        +nodes: Dict~address, NodeMetadata~
        +functions: Dict~address, FunctionMetadata~
        +instructions: Set~address~
        +refresh()
        +refresh_async()
        +get_node()
        +get_function()
        +get_functions_containing()
    }
    
    class FunctionMetadata {
        +address: Address
        +name: String
        +nodes: Dict~address, NodeMetadata~
        +edges: Dict~source, List~destination~~
        +size: Integer
        +node_count: Integer
        +instruction_count: Integer
        +cyclomatic_complexity: Integer
    }
    
    class NodeMetadata {
        +address: Address
        +size: Integer
        +instructions: Dict~address, size~
        +instruction_count: Integer
        +edge_out: Address
    }
    
    DatabaseMetadata "1" --> "many" FunctionMetadata: contains
    FunctionMetadata "1" --> "many" NodeMetadata: contains
```

Sources: [plugins/lighthouse/metadata.py:63-150](), [plugins/lighthouse/metadata.py:788-1031](), [plugins/lighthouse/metadata.py:1038-1099]()

### Metadata Collection Process

Collecting metadata is an upfront cost that occurs when Lighthouse is first loaded or when refreshed by the user. This process can be time-consuming for large databases, so it's performed asynchronously:

```mermaid
sequenceDiagram
    participant UI
    participant Metadata as DatabaseMetadata
    participant Disassembler
    
    UI->>Metadata: refresh_async()
    Metadata->>Metadata: Start worker thread
    activate Metadata
    Metadata->>Disassembler: Get function addresses
    Disassembler-->>Metadata: Return function addresses
    loop For each function
        Metadata->>Disassembler: Get function data
        Disassembler-->>Metadata: Return function data
        Metadata->>Metadata: Create FunctionMetadata
        loop For each node in function
            Metadata->>Disassembler: Get node data
            Disassembler-->>Metadata: Return node data
            Metadata->>Metadata: Create NodeMetadata
        end
    end
    Metadata->>Metadata: Cache all instructions
    Metadata->>Metadata: Build lookup indexes
    deactivate Metadata
    Metadata-->>UI: Metadata collection complete
```

Sources: [plugins/lighthouse/metadata.py:313-374](), [plugins/lighthouse/metadata.py:461-597]()

## Coverage Mapping

The DatabaseCoverage component is responsible for mapping raw coverage data (collected by external tools) onto the database structure represented by the metadata cache. This mapping enables Lighthouse to show function-level and basic block-level coverage information.

### Coverage Hierarchy

```mermaid
classDiagram
    class DatabaseCoverage {
        +name: String
        +filepath: String
        +_hitmap: Counter~address, count~
        +unmapped_addresses: Set~address~
        +nodes: Dict~address, NodeCoverage~
        +functions: Dict~address, FunctionCoverage~
        +instruction_percent: Float
        +update_metadata()
        +refresh()
        +add_data()
        +subtract_data()
    }
    
    class FunctionCoverage {
        +address: Address
        +nodes: Dict~address, NodeCoverage~
        +instruction_percent: Float
        +node_percent: Float
        +coverage_color: Color
        +hits: Integer
        +nodes_executed: Integer
        +instructions_executed: Integer
    }
    
    class NodeCoverage {
        +address: Address
        +executed_instructions: Dict~address, count~
        +instructions_executed: Integer
        +hits: Integer
        +executions: Float
    }
    
    DatabaseCoverage "1" --> "many" FunctionCoverage: contains
    FunctionCoverage "1" --> "many" NodeCoverage: contains
```

Sources: [plugins/lighthouse/coverage.py:39-173](), [plugins/lighthouse/coverage.py:720-805](), [plugins/lighthouse/coverage.py:811-848]()

### Coverage Mapping Process

The mapping process takes raw coverage data (addresses that were executed) and maps it to the database structure (functions and basic blocks):

```mermaid
flowchart TD
    A["Raw Coverage Data\n(Address Hit Counts)"] --> B["Map to Nodes (Basic Blocks)"]
    B --> C["Map Nodes to Functions"]
    C --> D["Calculate Coverage Statistics"]
    D --> E["Ready for Visualization"]
    
    subgraph "NodeCoverage"
        B1["Find Node for Address"] --> B2["Create/Update NodeCoverage"]
        B2 --> B3["Track Executed Instructions"]
    end
    
    subgraph "FunctionCoverage"
        C1["Find Functions for Node"] --> C2["Create/Update FunctionCoverage"]
        C2 --> C3["Link Node to Function"]
    end
    
    B --> B1
    C --> C1
```

Sources: [plugins/lighthouse/coverage.py:525-697]()

## Painting System

The DatabasePainter component is responsible for visualizing coverage data in the disassembler views. It uses an asynchronous painting mechanism to avoid freezing the UI during painting operations.

### Painting Architecture

```mermaid
classDiagram
    class DatabasePainter {
        <<abstract>>
        +palette: ColorPalette
        +director: CoverageDirector
        +_painted_nodes: Set~address~
        +_painted_instructions: Set~address~
        +start()
        +repaint()
        +force_repaint()
        +force_clear()
        +_paint_database()
        +_clear_database()
    }
    
    class IDAPainter {
        +_paint_instructions()
        +_clear_instructions()
        +_paint_nodes()
        +_clear_nodes()
        +_refresh_ui()
    }
    
    class BinjaPainter {
        +_paint_instructions()
        +_clear_instructions()
        +_paint_nodes()
        +_clear_nodes()
        +_refresh_ui()
    }
    
    DatabasePainter <|-- IDAPainter
    DatabasePainter <|-- BinjaPainter
```

Sources: [plugins/lighthouse/painting/painter.py:12-210]()

### Asynchronous Painting Process

The painting process is designed to be interruptible and asynchronous to maintain UI responsiveness:

```mermaid
sequenceDiagram
    participant UI
    participant Director as CoverageDirector
    participant Painter as DatabasePainter
    participant Worker as PaintingWorker
    participant Disassembler
    
    UI->>Director: Select coverage
    Director->>Director: Switch active coverage
    Director->>Painter: Notify coverage switched
    Painter->>Worker: Queue repaint message
    activate Worker
    Worker->>Worker: Priority paint visible areas
    Worker->>Disassembler: Paint instructions
    Worker->>Disassembler: Paint nodes
    Worker->>Disassembler: Refresh UI
    deactivate Worker
    Disassembler->>UI: Update display
```

Sources: [plugins/lighthouse/painting/painter.py:561-611](), [plugins/lighthouse/painting/painter.py:268-348]()

## Error Handling

The Core Engine includes a robust error handling system to deal with issues that may arise during coverage loading and mapping:

```mermaid
classDiagram
    class LighthouseError {
        <<Exception>>
    }
    
    class CoverageException {
        +name: String
        +description: String
        +filepath: String
        +verbose: String
    }
    
    class CoverageParsingError {
        +tracebacks: List
    }
    
    class CoverageMissingError
    
    class CoverageMappingAbsent {
        +coverage: DatabaseCoverage
    }
    
    class CoverageMappingSuspicious {
        +coverage: DatabaseCoverage
    }
    
    LighthouseError <|-- CoverageException
    CoverageException <|-- CoverageParsingError
    CoverageException <|-- CoverageMissingError
    CoverageException <|-- CoverageMappingAbsent
    CoverageException <|-- CoverageMappingSuspicious
```

Sources: [plugins/lighthouse/exceptions.py:9-109]()

## Summary

The Core Engine of Lighthouse is designed to efficiently manage, map, and visualize code coverage data. Its modular architecture allows for extensibility and integration with multiple disassemblers, while the asynchronous design ensures a responsive user interface even when working with large databases or complex coverage operations.

The four main components (CoverageDirector, DatabaseMetadata, DatabaseCoverage, and DatabasePainter) work together to provide a seamless experience for exploring and analyzing code coverage, enabling reverse engineers and security researchers to better understand program execution flow and identify areas of interest in their targets.

Sources: [plugins/lighthouse/director.py](), [plugins/lighthouse/metadata.py](), [plugins/lighthouse/coverage.py](), [plugins/lighthouse/painting/painter.py]()

---


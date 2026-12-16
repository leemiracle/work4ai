<!-- source: DeepWiki mcp.deepwiki.com · repo cyberkaida/reverse-engineering-assistant · page 7 Project System · fetched 2026-11-16 -->

# Project System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reverse-engineering-assistant/reverse_engineering_assistant/documents.py](reverse-engineering-assistant/reverse_engineering_assistant/documents.py)
- [reverse-engineering-assistant/reverse_engineering_assistant/tool.py](reverse-engineering-assistant/reverse_engineering_assistant/tool.py)

</details>



The Project System is a core component of the Reverse Engineering Assistant (ReVa) that provides persistence and organization for reverse engineering artifacts. It implements a document-based architecture for storing and retrieving analysis data across different reverse engineering sessions.

## Purpose and Scope

The Project System handles:
- Management of reverse engineering projects
- Storage and retrieval of documents representing reverse engineering artifacts
- Persistence of project data across sessions
- Consistent representation of various reverse engineering artifacts
- Serialization and deserialization of document data

For information about how the Project System integrates with specific tools, see [Ghidra Integration](#4).

Sources: [reverse_engineering_assistant/documents.py:3-19]()

## Architecture Overview

The Project System diagram below shows the main components and their relationships:

```mermaid
graph TD
    User["User"] --> |"creates/opens"| AP["AssistantProject"]
    AP --> |"contains"| AD["AssistantDocument[]"]
    AD --> |"types"| DT["Document Types"]
    DT --> DFD["DecompiledFunctionDocument"]
    DT --> CRD["CrossReferenceDocument"]
    DT --> SD["StringDocument"]
    AP --> |"stored in"| FS["File System"]
    FS --> PD[".cache/reverse-engineering-assistant/projects/[name]"]
    PD --> DocsDir["documents/"]
    PD --> IdxDir["index/"]
    DocsDir --> |"contains"| JF["JSON Files"]
    TI["ToolIntegration"] --> |"uses"| AP
```

Sources: [reverse_engineering_assistant/tool.py:10-14](), [reverse_engineering_assistant/tool.py:16-49]()

## Key Components

### AssistantProject

The `AssistantProject` class is the primary interface for project management:

```mermaid
classDiagram
    class AssistantProject {
        +String project
        +Path project_path
        +Path documents_path
        +get_projects() List[String]
        +reset_documents() void
        +add_document(name, document) Path
        +get_documents() List[AssistantDocument]
        +get_index_directory() Path
    }
```

Projects are stored on disk at `~/.cache/reverse-engineering-assistant/projects/<project_name>/`. Each project contains a `documents/` directory for storing document JSON files and an `index/` directory for search functionality.

Sources: [reverse_engineering_assistant/tool.py:16-94]()

### AssistantDocument

The document system is built around the `AssistantDocument` base class, which provides common functionality for all document types:

```mermaid
classDiagram
    class AssistantDocument {
        +String name
        +String content
        +Dict metadata
        +String document_type
        +to_json() String
        +from_json(json_str) AssistantDocument
        +type() Type[AssistantDocument]
    }
    
    AssistantDocument <|-- DecompiledFunctionDocument
    AssistantDocument <|-- CrossReferenceDocument
    AssistantDocument <|-- StringDocument
```

Sources: [reverse_engineering_assistant/documents.py:36-79]()

### Document Types

The system defines specialized document types for different reverse engineering artifacts:

#### DecompiledFunctionDocument

Represents a decompiled function in a binary:

```mermaid
classDiagram
    class DecompiledFunctionDocument {
        +String document_type = "decompiled_function"
        +String function_start_address
        +String function_end_address
        +String function_signature
        +List inbound_calls
        +List outbound_calls
        +bool is_external
        +bool is_thunk
    }
```

Sources: [reverse_engineering_assistant/documents.py:82-169]()

#### CrossReferenceDocument

Represents cross-references to and from a specific address:

```mermaid
classDiagram
    class CrossReferenceDocument {
        +String document_type = "cross_reference"
        +String subject_address
        +List references_to
        +List references_from
        +String symbol
    }
```

Sources: [reverse_engineering_assistant/documents.py:172-230]()

#### StringDocument

Represents a string found in the binary:

```mermaid
classDiagram
    class StringDocument {
        +String document_type = "string"
        +String address
    }
```

Sources: [reverse_engineering_assistant/documents.py:232-249]()

### ToolIntegration

The `ToolIntegration` class serves as a base for tool-specific integrations with the Project System:

```mermaid
classDiagram
    class ToolIntegration {
        +AssistantProject project
        +get_documents() List[AssistantDocument]
        +save_documents() void
    }
```

Tools that integrate with ReVa implement the `get_documents()` method to provide documents specific to that tool.

Sources: [reverse_engineering_assistant/tool.py:97-127]()

## Document Factory Pattern

The Project System implements a factory pattern for document creation and registration:

```mermaid
graph LR
    DT["document_type\ndecorator"] --> |"registers"| DTM["document_type_map"]
    JSON["JSON document"] --> |"deserialize"| AD["AssistantDocument.from_json()"]
    AD --> |"lookup in"| DTM
    DTM --> |"create specific\ndocument type"| SD["Specific Document\nInstance"]
```

Each document type is registered in the `document_type_map` using the `@document_type` decorator, enabling automatic deserialization to the correct document type.

Sources: [reverse_engineering_assistant/documents.py:30-34](), [reverse_engineering_assistant/documents.py:66-79]()

## File Storage and Serialization

Documents are serialized to JSON for storage and retrieved using the following process:

```mermaid
sequenceDiagram
    participant Proj as "AssistantProject"
    participant Doc as "AssistantDocument"
    participant FS as "File System"
    
    Note over Proj, FS: Document Storage
    Proj->>Doc: add_document("name", document)
    Doc->>Doc: to_json()
    Proj->>FS: write JSON to documents/name.json
    
    Note over Proj, FS: Document Retrieval
    Proj->>FS: read all JSON files from documents/
    FS->>Proj: JSON data
    Proj->>Doc: AssistantDocument.from_json()
    Doc->>Proj: Document instances
```

Sources: [reverse_engineering_assistant/documents.py:54-79](), [reverse_engineering_assistant/tool.py:59-84]()

## Project Operations

The Project System supports the following operations:

| Operation | Method | Description |
|-----------|--------|-------------|
| List projects | `AssistantProject.get_projects()` | Returns list of all project names |
| Create project | `AssistantProject(project_name)` | Creates a new project or opens existing one |
| Add document | `project.add_document(name, document)` | Adds a document to the project |
| Get documents | `project.get_documents()` | Retrieves all documents in a project |
| Reset documents | `project.reset_documents()` | Removes all documents from a project |

Sources: [reverse_engineering_assistant/tool.py:28-84]()

## Tool Integration Workflow

When a tool integrates with the Project System, it typically follows this workflow:

```mermaid
graph TD
    A["Create ToolIntegration\nsubclass"] --> B["Implement get_documents()\nmethod"]
    B --> C["Create AssistantProject"]
    C --> D["Create documents\nfor RE artifacts"]
    D --> E["Call save_documents()"]
    E --> F["Documents serialized\nto project directory"]
```

This allows reverse engineering tools like Ghidra to store their analysis results in a standardized format that can be processed by the Reverse Engineering Assistant.

Sources: [reverse_engineering_assistant/tool.py:97-127]()

## Storage Location

The Project System stores all data in the user's home directory:

```
~/.cache/reverse-engineering-assistant/
└── projects/
    └── [project_name]/
        ├── documents/
        │   ├── 0.json
        │   ├── 1.json
        │   └── ...
        └── index/
```

Each document is stored as a separate JSON file in the project's `documents/` directory. Rather than using document names as filenames (which could contain invalid characters), documents are assigned numeric filenames.

Sources: [reverse_engineering_assistant/tool.py:10-14](), [reverse_engineering_assistant/tool.py:59-72](), [reverse_engineering_assistant/tool.py:123-127]()

---


<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/LLMxMapReduce · page 5 Data Structures · fetched 2026-11-22 -->

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/evaluation/agents/judge.py](LLMxMapReduce_V2/evaluation/agents/judge.py)
- [LLMxMapReduce_V2/scripts/pipeline_start.sh](LLMxMapReduce_V2/scripts/pipeline_start.sh)
- [LLMxMapReduce_V2/src/data_structure/digest.py](LLMxMapReduce_V2/src/data_structure/digest.py)
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py](LLMxMapReduce_V2/src/decode/decode_pipeline.py)

</details>



This document describes the key data structures used in the LLMxMapReduce system. These data structures form the foundation for representing, processing, and organizing both the hierarchical structure and content of generated documents. Understanding these structures is critical for working with the system's encoding, hidden processing, and decoding phases.

For information about how these data structures are used within the pipeline system, see [Pipeline System](#5.2).

## Core Tree Structure

At the heart of LLMxMapReduce's document representation is a generic tree structure implemented through the `TreeNode` class. This structure provides the foundation for both document outlines and content organization.

```mermaid
classDiagram
    class TreeNode {
        +root: TreeNode
        +father: TreeNode
        +son: List[TreeNode]
        +name: str
        +depth: int
        +index: List[int]
        +dirty: bool
        +former_section: List[TreeNode]
        +subsection: List[TreeNode]
        +add_son(subsection)
        +delete_son(subsection)
        +update_section()
        +is_leaf: bool
        +all_section: List[TreeNode]
        +number_index: str
    }
    
    TreeNode --> TreeNode : father
    TreeNode --> "0..*" TreeNode : son
    TreeNode --> TreeNode : root
```

The `TreeNode` class implements a basic tree structure with the following key features:

- **Hierarchical Relationships**: Each node maintains references to its parent (`father`), children (`son`), and the tree root.
- **Position Tracking**: Nodes track their depth in the tree and indexed position.
- **Tree Manipulation**: Methods for adding and removing child nodes.
- **Section Management**: Maintains lists of preceding sections and subsections.
- **Numbering**: Generates hierarchical section numbers (e.g., "1.2.3") through the `number_index` property.

The `update_section()` method performs a traversal to update the `former_section` and `subsection` lists for all nodes in the tree, enabling efficient document navigation and processing.

Sources: [src/data_structure/treenode.py:1-81]()

## Skeleton Structure

The Skeleton represents the document outline with additional metadata for document generation. It extends the base tree structure with document-specific attributes.

```mermaid
classDiagram
    class TreeNode {
        +add_son(subsection)
        +update_section()
        +number_index: str
    }
    
    class SkeletonNode {
        +title: str
        +description: str
        +construction: str
        +analysis: str
        +block_cycle_count: int
        +digest_dict: MultiKeyDict
        +get_skeleton(...)
        +get_skeleton_title(...)
        +set_digest(key, digest_node)
        +parse_description()
    }
    
    class Skeleton {
        +is_compress_over: bool
        +references: set
        +root: SkeletonNode
        +raw_skeleton: str
        +suggestion: str
        +eval_score: int
        +eval_detail: str
        +parse_raw_skeleton(...)
        +check_bibkeys()
        +all_skeleton(...)
        +update(raw_outline)
        +survey_title: str
    }
    
    TreeNode <|-- SkeletonNode
    Skeleton o-- SkeletonNode : root
```

### SkeletonNode

The `SkeletonNode` extends `TreeNode` to store document outline information:

- **Content Metadata**: Stores title, description, construction and analysis information for each section.
- **Reference Management**: Maintains a `digest_dict` that maps citation keys to their corresponding digest objects.
- **Output Generation**: Methods to generate formatted output for various stages of document processing.

### Skeleton

The `Skeleton` class manages a tree of `SkeletonNode` objects:

- **Parsing**: `parse_raw_skeleton()` converts a textual outline into a tree of `SkeletonNode` objects.
- **Bibliography Verification**: `check_bibkeys()` ensures all citations in the skeleton have corresponding references.
- **Output Formatting**: `all_skeleton()` generates a formatted representation of the entire skeleton structure.

Sources: [src/data_structure/skeleton.py:1-179]()

## Content Structure

While the Skeleton represents the document outline, the Content structure holds the actual text that populates that outline.

```mermaid
classDiagram
    class TreeNode {
        +add_son(subsection)
        +update_section()
    }
    
    class ContentNode {
        +content: str
        +block_cycle_count: int
        +digests: dict
        +digest_nodes: MultiKeyDict
        +outline_node: SkeletonNode
        +failure_count: int
        +all_bibkeys: set
        +is_content_qualified: bool
        +update_content(new_content)
        +cite_papers()
        +titled_content(with_index)
        +survey_title: str
        +survey_label: str
        +title(with_index)
        +subcontents(with_index)
    }
    
    class Content {
        +outline: Skeleton
        +digests: dict
        +block_cycle_count: int
        +root: ContentNode
        +waiting_content: Queue
        +is_finish: bool
        +__iter__()
        +__next__()
        +init_content()
        +add_content(content_node)
        +all_content: str
        +section_dict: dict
    }
    
    TreeNode <|-- ContentNode
    Content o-- ContentNode : root
    ContentNode --> SkeletonNode : outline_node
```

### ContentNode

The `ContentNode` extends `TreeNode` to store document content:

- **Content Storage**: Holds the actual text content for a section.
- **Reference Linking**: Maintains references to the corresponding `SkeletonNode` and digest information.
- **Content Processing**: Methods for updating content, validating citations, and formatting.
- **Citation Management**: `cite_papers()` extracts and formats cited papers from the content.

### Content

The `Content` class manages a tree of `ContentNode` objects:

- **Initialization**: Creates a content tree that mirrors the structure of a given skeleton.
- **Processing Queue**: Manages a queue of nodes waiting to be processed.
- **Iterator Support**: Implements the iterator protocol for traversing content nodes.
- **Quality Control**: Tracks whether content is qualified and handles content completion.

The `Content` class uses gevent's `Queue` for asynchronous processing of content nodes, making it suitable for parallel processing within the LLMxMapReduce framework.

Sources: [src/data_structure/content.py:1-181]()

## Data Flow and Relationships

The following diagram illustrates how the different data structures interact within the LLMxMapReduce system:

```mermaid
flowchart TD
    subgraph "Document Representation"
        TS["TreeNode Structure"] --> SN["SkeletonNode (Outline)"]
        TS --> CN["ContentNode (Text)"]
    end
    
    subgraph "Document Managers"
        SN --> SK["Skeleton"]
        CN --> CT["Content"]
        SK --> CT
    end
    
    subgraph "Processing Pipeline"
        IN["Input Data"] --> ES["Encode Stage"]
        ES --> SK
        SK --> HS["Hidden Stage (MapReduce)"]
        HS --> DG["Digests"]
        DG --> CT
        CT --> DS["Decode Stage"]
        DS --> FD["Final Document"]
    end
```

### Skeleton to Content Flow

1. **Initialization**: The system first creates a `Skeleton` structure representing the document outline.
2. **Content Creation**: The `Content` is initialized based on the `Skeleton`, creating a parallel tree structure.
3. **Processing**: Each leaf `ContentNode` is processed separately, potentially in parallel.
4. **Assembly**: As content for nodes is completed, the parent nodes are processed recursively until the entire document is assembled.

### Tree-based Document Representation

Both `Skeleton` and `Content` extend the base `TreeNode` structure to represent hierarchical documents:

| Structure | Purpose | Base Class | Key Properties |
|-----------|---------|------------|---------------|
| TreeNode | Generic tree structure | - | father, son, depth, index |
| SkeletonNode | Document outline | TreeNode | title, description, digest_dict |
| ContentNode | Document content | TreeNode | content, outline_node, digest_nodes |

This design allows for efficient:
- Document structure manipulation
- Parallel processing of document sections
- Progressive document assembly
- Maintenance of relationships between outline and content

Sources: [src/data_structure/treenode.py:1-81](), [src/data_structure/skeleton.py:1-179](), [src/data_structure/content.py:1-181]()

## Additional Data Structures

While not fully documented in the provided code, the system references several other important data structures:

1. **Digest**: Represents processed information extracted from source documents, referenced by citation keys.
2. **MultiKeyDict**: A specialized dictionary implementation that allows multiple keys to map to the same value, used for managing reference citations.

These structures facilitate the integration of references and citations within the document generation process.

Sources: [src/data_structure/skeleton.py:4-6]()

---


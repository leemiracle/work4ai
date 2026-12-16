<!-- source: DeepWiki mcp.deepwiki.com · repo duoyang666/ai_novel · page 3 Knowledge Management · fetched 2026-11-12 -->

# Knowledge Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- chaishu/test.py
- vector/test.py

</details>



## Purpose and Overview

The Knowledge Management system in the AI Novel (多样智能) application provides comprehensive tools for organizing, analyzing, and retrieving information to support AI-driven content creation. This subsystem enables users to build structured knowledge repositories, create semantic relationships between concepts, and analyze literary works to extract valuable insights. For information on how this knowledge is applied to content creation, see [AI Content Creation](#2).

The knowledge management capabilities serve as the foundation for informed AI content generation, enabling context-aware responses and providing reference materials that enhance the quality and consistency of AI-generated content.

```mermaid
graph TD
    A["Knowledge Management System"] --> B["Knowledge Base"]
    A --> C["Knowledge Graph"]
    A --> D["Book Analysis Library"]
    
    B --> B1["Text Storage"]
    B --> B2["Vector Search"]
    B --> B3["Custom Parsing"]
    
    C --> C1["Node Editing"]
    C --> C2["Relationship Definition"]
    C --> C3["Node Merging"]
    
    D --> D1["Book Segmentation"]
    D --> D2["Character Analysis"]
    D --> D3["Plot Analysis"]
    D --> D4["Content Vectorization"]
    
    B2 -.-> |"Reference"| E["AI Content Creation"]
    C -.-> |"Reference"| E
    D -.-> |"Reference"| E
    
    style A stroke-width:2px
```

Sources: README.md

## Core Components

The Knowledge Management system consists of three primary components that work together to provide a comprehensive information management solution:

1. **Knowledge Base**: Stores and organizes text information with advanced search capabilities
2. **Knowledge Graph**: Creates and maintains relationships between knowledge entities
3. **Book Analysis Library**: Analyzes literary works to extract structured information

### Knowledge Base

The Knowledge Base component provides storage, retrieval, and processing of textual information. It enables users to import, organize, and search through collections of text documents to find relevant information for content creation.

#### Text Storage and Import

The Knowledge Base supports:
- Text file import with automatic encoding detection
- Support for multiple file formats including TXT, WORD, and others
- Customizable text chunking for optimal processing
- Manual and automatic text parsing

#### Vector Search

The system uses modern embedding techniques to create semantic representations of text:

```mermaid
flowchart LR
    A["Text Document"] --> B["Text Chunking"]
    B --> C["Vector Embedding"]
    C --> D["Vector Storage"]
    D --> E["Similarity Search"]
    
    subgraph "Search Process"
        F["User Query"] --> G["Query Embedding"]
        G --> H["Vector Similarity Calculation"]
        H --> I["Relevant Results"]
    end
    
    D -.-> H
```

Sources: vector/test.py

The vector embedding process utilizes the M3E model for text vectorization, which transforms text chunks into high-dimensional vectors that capture semantic meaning. These vectors are stored in a Chroma vector database, allowing for efficient similarity searches.

Key implementation features include:
- Configurable chunk size (default 500 characters)
- Configurable chunk overlap
- Multiple separator options ("\n", " ", "。", "，")
- Persistent vector storage for reuse

#### Custom Parsing

Added in recent updates, the Knowledge Base supports custom prompt-based parsing that allows users to:
- Define custom interpretation rules for imported knowledge
- Apply AI-powered analysis to extract specific types of information
- Create structured data from unstructured text

Sources: README.md (lines 31-32, 56-57)

### Knowledge Graph

The Knowledge Graph component provides a visual and structured representation of relationships between knowledge entities. It allows users to create, edit, and manage conceptual networks to support AI-driven content creation.

```mermaid
flowchart TD
    A["Knowledge Graph"] --> B["Nodes"]
    A --> C["Relationships"]
    
    B --> B1["Create Node"]
    B --> B2["Edit Node"]
    B --> B3["Delete Node"]
    B --> B4["Merge Nodes"]
    
    C --> C1["Define Relationship Types"]
    C --> C2["Create Relationships"]
    C --> C3["Edit Relationships"]
    
    D["Node Visualization"] --> D1["Graph View"]
    D --> D2["Node Information View"]
    
    A --> D
```

Sources: README.md (lines 72-73)

Key functionalities include:
- Node creation, editing, and deletion
- Relationship definition between nodes
- Node merging for consolidating similar concepts
- Graph visualization for exploring relationships
- Repeated parsing to update and refine the knowledge graph

The Knowledge Graph is particularly useful for:
- Organizing character relationships in stories
- Mapping plot developments and dependencies
- Creating concept hierarchies and networks
- Visualizing complex information structures

### Book Analysis Library

The Book Analysis Library (also referred to as the "拆书库" or "Book Disassembly Library") is specialized for analyzing literary works to extract structured information that can be used for content creation.

```mermaid
flowchart TD
    A["Book Analysis Library"] --> B["Book Importing"]
    A --> C["Automated Analysis"]
    A --> D["Analysis Results"]
    A --> E["Export Options"]
    
    B --> B1["Text File Import"]
    B --> B2["Chapter Detection"]
    B --> B3["Text Segmentation"]
    
    C --> C1["Character Analysis"]
    C --> C2["Plot Analysis"]
    C --> C3["Timeline Generation"]
    C --> C4["Style Analysis"]
    
    D --> D1["Character Information"]
    D --> D2["Plot Structure"]
    D --> D3["Timeline Data"]
    D --> D4["Stylistic Elements"]
    
    E --> E1["Export Summary"]
    E --> E2["Export Plot"]
    E --> E3["Export to Knowledge Graph"]
```

Sources: chaishu/test.py, README.md (lines 104-105, 152-156)

The Book Analysis Library processes literary works through several steps:
1. **Book Importing and Segmentation**: Imports book files and splits them into chapters using pattern recognition
2. **Automated Analysis**: Uses AI to analyze characters, plot, and writing style
3. **Data Extraction**: Extracts character details, plot elements, timelines, and stylistic patterns
4. **Results Organization**: Organizes analysis results for reference in content creation
5. **Export Options**: Provides multiple export formats including direct integration with the Knowledge Graph

The system performs several types of analysis:
- **Name Detection**: Identifies and catalogs character names
- **Tag Generation**: Creates descriptive tags for content categorization
- **Action Line Analysis**: Identifies and analyzes plot progressions
- **Character Description**: Extracts and synthesizes character traits and descriptions
- **Character Personality Analysis**: Generates personality profiles of characters
- **Timeline Construction**: Creates chronological mapping of events

## Text Vectorization

Text vectorization is a critical technology underpinning the Knowledge Management system. It enables semantic search and AI-powered information retrieval by converting text into numerical vectors that capture meaning.

```mermaid
flowchart LR
    A["Text Input"] --> B["Text Chunking"]
    B --> C["Vector Embedding"]
    C --> D["Vector Database"]
    
    E["Query Input"] --> F["Query Embedding"]
    F --> G["Similarity Calculation"]
    
    D --> G
    G --> H["Ranked Results"]
```

Sources: vector/test.py

The vectorization implementation uses:
- HuggingFaceEmbeddings with the M3E model
- Chroma vector database for storage and retrieval
- CPU-based processing (configurable)
- Persistent storage of vector embeddings

Performance benchmarks from the code comments:
- 215KB file: ~50 seconds vectorization time
- 431KB file: ~93 seconds vectorization time
- 862KB file: ~186 seconds vectorization time
- 2.65MB file: ~665 seconds vectorization time

## Integration with AI Content Creation

The Knowledge Management system integrates closely with the AI Content Creation component, providing contextual information to enhance content generation.

```mermaid
flowchart LR
    subgraph "Knowledge Management"
        A["Knowledge Base"] 
        B["Knowledge Graph"]
        C["Book Analysis Library"]
    end
    
    subgraph "AI Content Creation"
        D["Novel Writing"]
        E["Character Development"]
        F["Plot Generation"]
        G["Content Refinement"]
    end
    
    A --> |"Reference Material"| D
    A --> |"Facts & Context"| G
    
    B --> |"Relationship Context"| E
    B --> |"Consistency Checking"| G
    
    C --> |"Character Templates"| E
    C --> |"Plot Patterns"| F
    C --> |"Style Reference"| G
```

Sources: README.md

The integration points include:
- **Knowledge Base References in AI Dialogue**: AI conversations can reference knowledge base entries to provide factual support
- **Knowledge Graph Integration**: Character and plot relationships from the knowledge graph inform content creation
- **Book Analysis for Inspiration**: The book analysis library provides character and plot patterns that can serve as inspiration
- **Custom Settings**: Knowledge tags can be referenced in custom settings for content creation

## Technical Implementation

### Data Storage and Processing

The Knowledge Management system employs several data storage and processing approaches:

1. **File System Storage**:
   - Text files for raw document storage
   - Directory-based organization for analysis results
   - Export files for analysis outcomes

2. **Vector Database**:
   - Chroma vector database for embedding storage
   - Similarity search functionality
   - Persistent storage of vector data

3. **In-Memory Processing**:
   - Text splitting and processing
   - Pattern recognition for chapter detection
   - AI analysis integration

### AI Model Integration

The Knowledge Management system leverages AI models for various analysis tasks:

```mermaid
flowchart TD
    A["Knowledge Management"] --> B["AI Integration"]
    
    B --> C["Text Analysis"]
    B --> D["Knowledge Extraction"]
    B --> E["Custom Parsing"]
    
    C --> C1["LLM-Based Analysis"]
    C --> C2["Vector Embedding"]
    
    D --> D1["Entity Recognition"]
    D --> D2["Relationship Extraction"]
    
    E --> E1["Custom Prompt Templates"]
    E --> E2["AI-Powered Parsing"]
    
    F["AI Models"] --> C1
    F --> D1
    F --> E2
    
    G["Local Embedding Models"] --> C2
```

Sources: chaishu/test.py, vector/test.py

The system utilizes:
- Large Language Models for text analysis and interpretation
- Local embedding models (M3E) for vector representation
- Custom prompt templates for specialized analysis
- ChainLLM-based processing workflows

## User Interaction

Users interact with the Knowledge Management system through several interfaces:

1. **Knowledge Base Interface**:
   - File import and management
   - Search functionality
   - Custom parsing configuration

2. **Knowledge Graph Interface**:
   - Node creation and editing
   - Relationship management
   - Graph visualization

3. **Book Analysis Interface**:
   - Book import and processing
   - Analysis configuration
   - Results visualization and export

Each interface provides a set of tools specific to its knowledge management function, allowing users to effectively organize, analyze, and utilize information for AI-powered content creation.

## Summary

The Knowledge Management system provides a comprehensive set of tools for organizing, analyzing, and utilizing information to support AI-driven content creation. Through its three main components—Knowledge Base, Knowledge Graph, and Book Analysis Library—it enables users to build structured knowledge repositories, create semantic relationships between concepts, and extract valuable insights from literary works.

The system leverages modern technologies such as vector embeddings and AI analysis to provide powerful knowledge management capabilities that enhance the quality and consistency of AI-generated content.

---


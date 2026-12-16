<!-- source: DeepWiki mcp.deepwiki.com · repo llmware-ai/llmware · page 5 Document Processing · fetched 2026-11-13 -->

# Document Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [examples/Parsing/README.md](examples/Parsing/README.md)
- [llmware/lib/darwin/arm64/llmware/.dylibs/libbson-1.0.0.0.0.dylib](llmware/lib/darwin/arm64/llmware/.dylibs/libbson-1.0.0.0.0.dylib)
- [llmware/lib/darwin/arm64/llmware/.dylibs/libmongoc-1.0.0.0.0.dylib](llmware/lib/darwin/arm64/llmware/.dylibs/libmongoc-1.0.0.0.0.dylib)
- [llmware/lib/darwin/arm64/llmware/.dylibs/libpng16.16.dylib](llmware/lib/darwin/arm64/llmware/.dylibs/libpng16.16.dylib)
- [llmware/lib/darwin/arm64/llmware/.dylibs/libxml2.2.dylib](llmware/lib/darwin/arm64/llmware/.dylibs/libxml2.2.dylib)
- [llmware/lib/darwin/arm64/llmware/liboffice_llmware.so](llmware/lib/darwin/arm64/llmware/liboffice_llmware.so)
- [llmware/lib/darwin/arm64/llmware/libpdf_llmware.so](llmware/lib/darwin/arm64/llmware/libpdf_llmware.so)

</details>



Document processing in llmware provides comprehensive capabilities for parsing, text extraction, and chunking across multiple document formats. This system forms the foundation of the Knowledge Ingestion Pipeline, converting raw documents into structured text chunks that can be indexed, searched, and used for RAG applications.

For information about using processed documents in retrieval workflows, see [Library](#3.1). For details about embedding generation from processed text, see [Embeddings](#3.5).

## Architecture Overview

The document processing system is built around native C libraries that provide high-performance parsing for major document formats, integrated through Python interfaces in the `Parser` module.

### Document Processing Pipeline

```mermaid
flowchart TD
    Input["Document Files<br/>(PDF, DOCX, PPTX, XLSX, TXT, HTML, etc.)"] --> Parser["Parser Module<br/>llmware.parsers"]
    
    Parser --> PDFParser["libpdf_llmware.so<br/>ISO-32000 PDF Parser"]
    Parser --> OfficeParser["liboffice_llmware.so<br/>ISO-29500 Office Parser"]
    Parser --> TextParser["Text Parsers<br/>(TXT, HTML, CSV, etc.)"]
    
    PDFParser --> TextChunks["Text Chunks<br/>with Metadata"]
    OfficeParser --> TextChunks
    TextParser --> TextChunks
    
    TextChunks --> Library["Library<br/>Document Collection Manager"]
    Library --> TextDB["Text Collection Database<br/>(MongoDB/Postgres/SQLite)"]
    
    style PDFParser fill:#f9f9f9
    style OfficeParser fill:#f9f9f9
    style TextParser fill:#f9f9f9
```

Sources: [NOTICE:14-16](), [NOTICE:16-18]()

## Core Parsing Components

The document processing system uses specialized native libraries for different document types, providing optimal performance and standards compliance.

### Native Parser Libraries

```mermaid
graph TB
    subgraph "Native C Libraries"
        PDFLib["libpdf_llmware<br/>PDF Parser<br/>ISO-32000 Standard"]
        OfficeLib["liboffice_llmware<br/>Office XML Parser<br/>ISO-29500 Standard"]
        GraphLib["libgraph_llmware<br/>NLP Utilities<br/>Text Processing"]
    end
    
    subgraph "Python Parser Interface"
        ParserModule["llmware.parsers<br/>Python Interface Layer"]
    end
    
    subgraph "Platform Libraries"
        DarwinLibs["Darwin ARM64<br/>(.so/.dylib files)"]
        LinuxLibs["Linux Libraries<br/>(Platform Specific)"]
        WindowsLibs["Windows Libraries<br/>(Platform Specific)"]
    end
    
    ParserModule --> PDFLib
    ParserModule --> OfficeLib
    ParserModule --> GraphLib
    
    PDFLib --> DarwinLibs
    OfficeLib --> DarwinLibs
    GraphLib --> DarwinLibs
    
    PDFLib --> LinuxLibs
    OfficeLib --> LinuxLibs
    GraphLib --> LinuxLibs
    
    PDFLib --> WindowsLibs
    OfficeLib --> WindowsLibs
    GraphLib --> WindowsLibs
```

Sources: [NOTICE:14-18](), [llmware/lib/darwin/arm64/llmware/libpdf_llmware.so](), [llmware/lib/darwin/arm64/llmware/liboffice_llmware.so]()

### Supported Document Formats

| Format | Parser | Description | Standards |
|--------|--------|-------------|-----------|
| PDF | `libpdf_llmware` | Portable Document Format parsing | ISO-32000 |
| DOCX | `liboffice_llmware` | Microsoft Word documents | ISO-29500 |
| PPTX | `liboffice_llmware` | Microsoft PowerPoint presentations | ISO-29500 |
| XLSX | `liboffice_llmware` | Microsoft Excel spreadsheets | ISO-29500 |
| TXT | Text Parser | Plain text files | UTF-8/ASCII |
| HTML | Text Parser | HTML documents | HTML5 |
| CSV | Text Parser | Comma-separated values | RFC 4180 |
| JSON | Text Parser | JSON documents | RFC 7159 |

Sources: [NOTICE:14-18]()

## Text Extraction and Chunking

The parsing system extracts text content and automatically chunks it into manageable segments for downstream processing. Each chunk includes metadata about its source document and position.

### Chunking Strategy

```mermaid
flowchart LR
    Document["Source Document"] --> Extraction["Text Extraction<br/>Preserve Structure"]
    
    Extraction --> Chunking["Intelligent Chunking<br/>- Paragraph boundaries<br/>- Sentence boundaries<br/>- Token limits<br/>- Semantic coherence"]
    
    Chunking --> Metadata["Metadata Assignment<br/>- Document ID<br/>- Page number<br/>- Chunk sequence<br/>- Character positions<br/>- Document type"]
    
    Metadata --> Storage["Chunk Storage<br/>Ready for indexing"]
    
    style Extraction fill:#f9f9f9
    style Chunking fill:#f9f9f9
    style Metadata fill:#f9f9f9
```

Sources: [NOTICE:18]()

### Chunk Metadata Structure

Each processed text chunk contains comprehensive metadata for traceability and retrieval:

```mermaid
classDiagram
    class TextChunk {
        +text: string
        +doc_id: string
        +chunk_id: string
        +page_num: integer
        +block_sequence: integer
        +char_start: integer
        +char_end: integer
        +word_count: integer
        +special_field1: string
        +file_type: string
        +file_source: string
        +added_to_collection: timestamp
        +table: boolean
        +header_text: string
        +external_files: list
        +coords_x: float
        +coords_y: float
        +coords_cx: float
        +coords_cy: float
    }
    
    class DocumentMetadata {
        +filename: string
        +file_type: string
        +file_size: integer
        +pages: integer
        +author: string
        +subject: string
        +creator: string
        +producer: string
        +created_date: timestamp
        +modified_date: timestamp
    }
    
    TextChunk --> DocumentMetadata : "belongs to"
```

Sources: [NOTICE:14-18]()

## Parser Integration with Library System

The document processing components integrate seamlessly with the `Library` class to provide a complete document ingestion workflow.

### Integration Architecture

```mermaid
sequenceDiagram
    participant User
    participant Library
    participant Parser
    participant PDFLib as "libpdf_llmware"
    participant OfficeLib as "liboffice_llmware"
    participant Database
    
    User->>Library: "add_files('/path/to/docs')"
    Library->>Library: "scan directory for documents"
    
    loop "For each document"
        Library->>Parser: "parse_document(file_path, file_type)"
        
        alt "PDF Document"
            Parser->>PDFLib: "extract_text_with_coordinates()"
            PDFLib-->>Parser: "text chunks + metadata"
        else "Office Document"
            Parser->>OfficeLib: "parse_office_xml()"
            OfficeLib-->>Parser: "text chunks + metadata"
        else "Text Document"
            Parser->>Parser: "parse_text_format()"
            Parser-->>Parser: "text chunks + metadata"
        end
        
        Parser-->>Library: "structured text chunks"
        Library->>Database: "insert chunks with metadata"
    end
    
    Library-->>User: "ingestion complete"
```

Sources: [NOTICE:14-18]()

## Platform Support and Dependencies

The document processing system provides native libraries for multiple platforms, ensuring optimal performance across different deployment environments.

### Platform Library Distribution

```mermaid
graph TD
    subgraph "Platform Libraries"
        Darwin["Darwin ARM64<br/>llmware/lib/darwin/arm64/"]
        Linux["Linux x86_64<br/>llmware/lib/linux/"]
        Windows["Windows x64<br/>llmware/lib/windows/"]
    end
    
    subgraph "Darwin Dependencies"
        DarwinPDF["libpdf_llmware.so"]
        DarwinOffice["liboffice_llmware.so"]
        DarwinDeps[".dylibs/<br/>libmongoc, libbson<br/>libpng, libxml2<br/>libzip, libsqlite3"]
    end
    
    subgraph "Shared Dependencies"
        MongoDB["MongoDB C Driver<br/>libmongoc/libbson"]
        LibPNG["PNG Support<br/>libpng16"]
        LibXML["XML Processing<br/>libxml2"]
        LibZip["Archive Support<br/>libzip"]
        SQLite["Database Support<br/>libsqlite3"]
    end
    
    Darwin --> DarwinPDF
    Darwin --> DarwinOffice
    Darwin --> DarwinDeps
    
    DarwinDeps --> MongoDB
    DarwinDeps --> LibPNG
    DarwinDeps --> LibXML
    DarwinDeps --> LibZip
    DarwinDeps --> SQLite
```

Sources: [llmware/lib/darwin/arm64/llmware/.dylibs/libmongoc-1.0.0.0.0.dylib](), [llmware/lib/darwin/arm64/llmware/.dylibs/libbson-1.0.0.0.0.dylib](), [llmware/lib/darwin/arm64/llmware/.dylibs/libpng16.16.dylib](), [llmware/lib/darwin/arm64/llmware/.dylibs/libxml2.2.dylib]()

### Dependency Licensing

The document processing system includes several open-source dependencies with specific licensing requirements:

| Component | License | Purpose |
|-----------|---------|---------|
| `libpdf_llmware` | Apache 2.0 | PDF parsing (ISO-32000) |
| `liboffice_llmware` | Apache 2.0 | Office XML parsing (ISO-29500) |
| `libgraph_llmware` | Apache 2.0 | NLP utilities |
| MongoDB C Driver | Apache 2.0 | Database connectivity |
| libpng | PNG Reference Library License | Image processing |
| libxml2 | MIT License | XML processing |
| libzip | BSD 3-Clause | Archive handling |
| SQLite | Public Domain | Database support |

Sources: [NOTICE:14-18](), [NOTICE:40-101]()

## Performance Characteristics

The native C implementation of document parsers provides significant performance advantages over pure Python implementations:

### Parser Performance Features

- **Native Speed**: C-based parsers eliminate Python interpretation overhead
- **Memory Efficient**: Direct memory management for large document processing
- **Standards Compliant**: Full implementation of ISO document standards
- **Concurrent Processing**: Thread-safe libraries support parallel document processing
- **Incremental Processing**: Stream-based parsing for large files

### Optimization Strategies

```mermaid
flowchart TD
    LargeDoc["Large Document<br/>(>100MB)"] --> StreamParse["Stream-based Parsing<br/>Process in chunks"]
    
    MultiDoc["Multiple Documents"] --> ParallelProc["Parallel Processing<br/>Thread-safe parsers"]
    
    ComplexDoc["Complex Layout<br/>(Tables, Images)"] --> StructurePreserv["Structure Preservation<br/>Coordinate tracking"]
    
    StreamParse --> OptimizedChunks["Optimized Text Chunks"]
    ParallelProc --> OptimizedChunks
    StructurePreserv --> OptimizedChunks
    
    OptimizedChunks --> FastRetrieval["Fast Retrieval<br/>Indexed chunks"]
```

Sources: [NOTICE:24]()

---


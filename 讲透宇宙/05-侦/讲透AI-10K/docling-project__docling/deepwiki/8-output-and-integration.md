<!-- source: DeepWiki mcp.deepwiki.com · repo docling-project/docling · page 8 Output and Integration · fetched 2026-11-19 -->

# Output and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/picture_annotations.png](docs/assets/picture_annotations.png)
- [docs/assets/visual_grounding.png](docs/assets/visual_grounding.png)
- [docs/concepts/docling_document.md](docs/concepts/docling_document.md)
- [docs/concepts/index.md](docs/concepts/index.md)
- [docs/examples/index.md](docs/examples/index.md)
- [docs/integrations/index.md](docs/integrations/index.md)
- [docs/integrations/metaxy.md](docs/integrations/metaxy.md)
- [docs/integrations/opencontracts.md](docs/integrations/opencontracts.md)
- [docs/integrations/semantica.md](docs/integrations/semantica.md)

</details>



This page provides an overview of Docling's export capabilities and integration pathways with downstream AI and ML systems. After processing input files into the unified `DoclingDocument` data model, Docling provides multiple serialization routines, segmentation strategies, and framework connectors.

**Scope:** This page presents a high-level overview of `DoclingDocument` export features, chunking strategies, and downstream integrations. For detailed specifications, consult the child pages: [Export Formats](#8.1), [Document Chunking](#8.2), [Framework Integrations](#8.3), and [MCP Server Integration](#8.4).

---

## Export Formats Overview

Docling supports multiple serialization and export formats derived from the core `DoclingDocument` schema, maintained via polymorphic serializer classes in `docling_core.transforms.serializer` [docling_core/types/doc.py:13-26]().

### Diagram: Export Architecture

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        DLDoc["DoclingDocument Representation"]
        ExportOut["Downstream Export Outputs"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        Root["DoclingDocument<br/>[docling_core.types.doc.DoclingDocument]"]
        Body["body<br/>[NodeItem]"]
        Texts["texts<br/>[List[TextItem]]"]
        Tables["tables<br/>[List[TableItem]]"]
        Serializer["BaseDocSerializer<br/>[docling_core.transforms.serializer]"]
        MarkdownSer["MarkdownDocSerializer"]
        HtmlSer["HTMLDocSerializer"]
    end

    DLDoc --> Root
    Root --> Body
    Body --> Texts
    Body --> Tables
    Root --> Serializer
    Serializer --> MarkdownSer
    Serializer --> HtmlSer
    MarkdownSer --> ExportOut
    HtmlSer --> ExportOut
```

*Figure: Bridging document objects to export targets using serializers.*

Sources:  
- [docling_core/types/doc.py:13-26]()  
- [docling_core/transforms/serializer/html.py:39-43]()  

### Supported Export Target Use Cases

Docling supports serialization into formats such as Markdown, JSON, HTML, DocTags, LaTeX, YAML, and tabular CSV/DataFrame structures [docling_core/types/doc.py:13-26](). For comprehensive usage patterns, configuration parameters, and code snippets, see [Export Formats](#8.1).

Sources:  
- [docling_core/types/doc.py:13-26]()  
- [docs/concepts/serialization.md:41-59]()

---

## Document Chunking

To support Retrieval-Augmented Generation (RAG) and LLM contexts, Docling implements document chunking strategies that segment the unified document representation into semantic units.

### Diagram: Chunking Architecture

```mermaid
graph TB
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        InputDoc["Source Document"]
        SemanticChunks["Contextualized Chunks"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        DocObj["DoclingDocument<br/>[docling_core.types.doc.DoclingDocument]"]
        ChunkerBase["BaseChunker"]
        Hybrid["HybridChunker<br/>[docling.chunking.HybridChunker]"]
        Hierarchical["HierarchicalChunker"]
    end

    InputDoc --> DocObj
    DocObj --> ChunkerBase
    ChunkerBase --> Hybrid
    ChunkerBase --> Hierarchical
    Hybrid --> SemanticChunks
    Hierarchical --> SemanticChunks
```

*Figure: Mapping document chunkers to semantic text outputs.*

Sources:  
- [docs/concepts/chunking.md:1-120]()  
- [docs/examples/hybrid_chunking.ipynb:21-23]()

For details on hybrid, hierarchical, and line-based token chunkers, see [Document Chunking](#8.2).

---

## Framework Integrations

Docling integrates with prominent AI development frameworks to streamline pipeline assembly [docs/integrations/index.md:1-15]().

### Diagram: Integration Architecture

```mermaid
graph LR
    subgraph CodeEntitySpace ["Code Entity Space"]
        Converter["DocumentConverter<br/>[docling.document_converter.DocumentConverter]"]
        Doc["DoclingDocument<br/>[docling_core.types.doc.DoclingDocument]"]
        LangChain["DoclingLoader<br/>[langchain]"]
        LlamaIndex["DoclingDataConnector<br/>[llamaindex]"]
        Haystack["DoclingConverter<br/>[haystack]"]
    end

    Converter --> Doc
    Doc --> LangChain
    Doc --> LlamaIndex
    Doc --> Haystack
```

*Figure: Framework connectors consuming DoclingDocument instances.*

Sources:  
- [docling/document_converter.py:30-60]()  
- [docs/integrations/index.md:1-15]()

For integration guides covering LangChain, LlamaIndex, Haystack, CrewAI, and Semantica, see [Framework Integrations](#8.3).

---

## MCP Server Integration

Docling features a Model Control Protocol (MCP) server integration, allowing AI agents and assistants to dynamically query document contents, structures, and metadata.

For details on agent skills directories and the skill router configuration, see [MCP Server Integration](#8.4).

Sources:  
- Wiki Table of Contents (section 8.4)

---

## Specialized Document Enrichments

Docling supports post-conversion enrichment models that add semantic metadata, image descriptions, and structured extractions to `DoclingDocument` instances [docs/examples/enrich_doclingdocument.py:38-41]().

Sources:  
- [docs/examples/enrich_doclingdocument.py:38-41]()  
- [docs/examples/enrich_doclingdocument.py:91-115]()

---

# Summary

Docling provides robust output and export mechanisms via the `DoclingDocument` schema, supporting granular export formats, hierarchical chunking strategies for RAG, framework connectors, and MCP server capabilities.

For technical details, consult the linked child pages:
- [Export Formats](#8.1)
- [Document Chunking](#8.2)
- [Framework Integrations](#8.3)
- [MCP Server Integration](#8.4)

---

Sources:  
- [docling_core/types/doc.py:13-26]()  
- [docling_core/transforms/serializer/html.py:39-43]()  
- [docling/document_converter.py:30-60]()  
- [docs/concepts/chunking.md:1-120]()  
- [docs/integrations/index.md:1-15]()  
- [docs/examples/enrich_doclingdocument.py:38-41]()

---


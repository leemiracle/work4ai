<!-- source: DeepWiki mcp.deepwiki.com · repo semantica-agi/semantica · page 6 Export & Visualization · fetched 2026-11-19 -->

# Export & Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [semantica/export/arrow_exporter.py](semantica/export/arrow_exporter.py)
- [semantica/export/csv_exporter.py](semantica/export/csv_exporter.py)
- [semantica/export/graph_exporter.py](semantica/export/graph_exporter.py)
- [semantica/visualization/config.py](semantica/visualization/config.py)
- [tests/export/test_nested_confidence_export.py](tests/export/test_nested_confidence_export.py)

</details>



The **Export & Visualization** module bridges Semantica's internal Knowledge Graph (KG) representations (`KnowledgeGraph`, `ContextGraph`) with external systems, persistence layers, and human analysts. It handles the serialization of graph structures, bi-temporal facts, and decision metadata into industry-standard graph formats, relational columns, and interactive visual dashboards (`semantica.export`, `semantica.visualization`) [semantica/export/graph_exporter.py:1-46](), [semantica/visualization/config.py:1-37]().

### Architectural Positioning

Export and visualization operate as the final tier of the pipeline, consuming graph instances and query results from backend stores (`GraphStore`, vector stores, and relational registries) to produce structured interchange files or visual artifacts.

### Diagram: Export Data Flow and Subsystem Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        EKG["KnowledgeGraph Instance"]
        ONT["OntologyEngine Schema"]
        DEC["DecisionRecorder Records"]
    end

    subgraph "Code Entity Space"
        EXP["semantica.export.GraphExporter"]
        PARQ["semantica.export.ParquetExporter"]
        CSV["semantica.export.CSVExporter"]
        ARROW["semantica.export.ArrowExporter"]
    end

    EKG -->|graph data| EXP
    EKG -->|entities/relations| PARQ
    EKG -->|entities/relations| CSV
    EKG -->|entities/relations| ARROW
    ONT -->|schemas| EXP
    DEC -->|records| EXP

    EXP --> Files[/"Files: GraphML, GEXF, DOT, JSON"/]
    PARQ --> ParquetFiles[/"Files: Parquet Columnar Storage"/]
    CSV --> CsvFiles[/"Files: CSV Entities & Relations"/]
    ARROW --> ArrowFiles[/"Files: Apache Arrow IPC"/]
```

Sources: [semantica/export/graph_exporter.py:1-67](), [semantica/export/arrow_exporter.py:146-204](), [semantica/export/csv_exporter.py:51-115]()

---

## 6.1 Export Module (`semantica.export`)

The `semantica.export` module provides a unified serialization interface for Knowledge Graphs and structured metadata. It supports a broad range of export formats widely used in semantic web, multi-model graph databases, analytics warehouses, and tabular exchange:

- **RDF Formats:** Turtle, RDF/XML, JSON-LD, N-Triples, N3 via dedicated exporters.
- **Graph & LPG Formats:** GraphML, GEXF, DOT, and JSON via `GraphExporter` [semantica/export/graph_exporter.py:46-67]().
- **Tabular & Columnar Formats:** Standard CSV via `CSVExporter`, Neo4j bulk import CSV, Apache Parquet via `ParquetExporter`, and Apache Arrow IPC via `ArrowExporter` [semantica/export/arrow_exporter.py:146-204](), [semantica/export/csv_exporter.py:51-115]().
- **Semantic Network, OWL, & Vector Formats:** YAML semantic networks, OWL/XML, and Vector formats [semantica/export/graph_exporter.py:1-23]().
- **Report Generation:** HTML, Markdown, JSON, and plain text reports via `ReportGenerator`.

For details on configuration, method registries, endpoint handling (`canonical_endpoints`), and custom exporters, see the child page [Export Module (semantica.export)](#6.1).

Sources: [semantica/export/graph_exporter.py:1-188](), [semantica/export/csv_exporter.py:51-186](), [semantica/export/arrow_exporter.py:146-204]()

---

## 6.2 Visualization (`semantica.visualization`)

The `semantica.visualization` module facilitates the rendering of knowledge graphs, ontologies, embeddings, temporal data, semantic networks, and analytics into interactive and static visual formats. Key visualizer coordinators and configuration components include:

- **`VisualizationConfig`:** Manages environment variables, YAML/JSON/TOML config files, and programmatic settings for layouts, color schemes, and projection parameters [semantica/visualization/config.py:46-63]().
- **`KGVisualizer`:** Renders interactive network graphs, communities, and centrality-based node sizing.
- **`OntologyVisualizer`:** Displays class hierarchy trees, property graphs, and class-property matrices.
- **`EmbeddingVisualizer`:** Projects high-dimensional vectors into 2D/3D via UMAP, t-SNE, or PCA.
- **`TemporalVisualizer` & `AnalyticsVisualizer`:** Illustrate bi-temporal lifelines, timelines, and metric evolution.

### Diagram: Visualization Normalization and Layout Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        RAW["KnowledgeGraph Instance / Dict"]
        ONT_IN["Ontology Structure / Classes"]
        EMB_IN["Embedding Matrix (n_samples, n_features)"]
    end

    subgraph "Code Entity Space"
        CFG["semantica.visualization.VisualizationConfig"]
        NORM["semantica.visualization.KGVisualizer"]
        LAYOUT["Layout Engines: ForceDirected / Hierarchical"]
        RENDER["Plotly / Matplotlib Render Engines"]
    end

    RAW -->|raw graph| NORM
    ONT_IN -->|ontology dict| RENDER
    EMB_IN -->|vectors| RENDER
    CFG -->|configuration parameters| LAYOUT
    NORM -->|canonical dict| LAYOUT
    LAYOUT -->|coordinates| RENDER
    RENDER -->|HTML/SVG/PNG/Interactive| Outputs[/"Visual Dashboards & Charts"/]
```

Sources: [semantica/visualization/config.py:46-165]()

For complete technical coverage, see the child page [Visualization (semantica.visualization)](#6.2).

---

# Summary

The Export & Visualization layer forms a critical interface between Semantica's internal graph data structures and external consumers or analysts. Exporters convert KG and ontology data into interoperable formats suitable for storage, ingestion, or analytics. Visualizers provide graphical and temporal context to the data, enabling human users to explore and interpret knowledge graphs interactively.

For detailed usage and API references, please visit the dedicated child pages:  
- [Export Module (semantica.export)](#6.1)  
- [Visualization (semantica.visualization)](#6.2)

---


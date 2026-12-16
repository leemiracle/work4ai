<!-- source: DeepWiki mcp.deepwiki.com · repo ultralytics/ultralytics · page 13 Dataset Explorer · fetched 2026-11-19 -->

# Dataset Explorer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/datasets/detect/index.md](docs/en/datasets/detect/index.md)
- [docs/en/datasets/explorer/api.md](docs/en/datasets/explorer/api.md)
- [docs/en/datasets/explorer/dashboard.md](docs/en/datasets/explorer/dashboard.md)
- [docs/en/datasets/explorer/explorer.md](docs/en/datasets/explorer/explorer.md)
- [docs/en/datasets/explorer/index.md](docs/en/datasets/explorer/index.md)
- [docs/en/datasets/index.md](docs/en/datasets/index.md)
- [docs/en/datasets/obb/index.md](docs/en/datasets/obb/index.md)
- [docs/en/datasets/pose/index.md](docs/en/datasets/pose/index.md)
- [docs/en/datasets/segment/index.md](docs/en/datasets/segment/index.md)

</details>



The **Dataset Explorer** is a comprehensive toolset built on the Ultralytics YOLO infrastructure designed for large-scale computer vision dataset analysis. It enables users to perform semantic searches, execute SQL queries, and leverage AI-powered natural language insights to understand their data better.

!!! warning "Deprecation Note"
    As of **`ultralytics>=8.3.12`**, Ultralytics Explorer has been removed from the main package. To continue using these features locally, install `pip install ultralytics==8.3.11`. Similar and expanded dataset exploration features are now available on the [Ultralytics Platform](https://platform.ultralytics.com/) [docs/en/datasets/explorer/explorer.md:50-52](), [docs/en/datasets/explorer/api.md:9-11](), [docs/en/datasets/explorer/dashboard.md:10-12](), [docs/en/datasets/explorer/index.md:9-11]().

## System Overview

The Dataset Explorer bridges the gap between raw dataset files (YAML/Images) and advanced analytical queries. It utilizes **LanceDB**, a serverless vector database, to store and query image embeddings on-disk, allowing it to scale to massive datasets like COCO without exhausting system memory [docs/en/datasets/explorer/api.md:55-57](), [docs/en/datasets/explorer/index.md:40-42]().

### High-Level Architecture

The following diagram illustrates how the `Explorer` class interacts with the underlying YOLO ecosystem and external AI services.

**Dataset Explorer Logic Flow**
```mermaid
graph TD
    subgraph "User Interface"
        [CLI] --> "yolo explorer"
        [GUI] --> "Explorer GUI"
        [Notebook] --> "Jupyter Notebook"
    end

    subgraph "Core Logic"
        [ExplorerClass] --> "ultralytics.data.explorer.Explorer"
        [LDB] --> "LanceDB (Vector Store)"
    end

    subgraph "External Integrations"
        [Model] --> "YOLO Model (yolo11n.pt)"
        [OpenAI] --> "OpenAI API (Ask AI)"
    end

    [CLI] --> [ExplorerClass]
    [GUI] --> [ExplorerClass]
    [Notebook] --> [ExplorerClass]
    [ExplorerClass] -- "create_embeddings_table()" --> [Model]
    [ExplorerClass] -- "Stores/Queries" --> [LDB]
    [ExplorerClass] -- "Natural Language Translation" --> [OpenAI]
```
**Sources:** [docs/en/datasets/explorer/explorer.md:46-48](), [docs/en/datasets/explorer/api.md:13-16](), [docs/en/datasets/explorer/api.md:42-43](), [docs/en/datasets/explorer/dashboard.md:14-15](), [docs/en/datasets/explorer/index.md:44-46]()

## Core Capabilities

### 1. Semantic and Similarity Search
The system allows users to find visually similar images based on vector distance in an embedding space. This is achieved by passing dataset images through a pre-trained YOLO model to generate feature vectors [docs/en/datasets/explorer/explorer.md:63-65](), [docs/en/datasets/explorer/api.md:63-65](), [docs/en/datasets/explorer/dashboard.md:42-44]().
- **Index Search**: Find images similar to a specific index in the dataset using `exp.get_similar(idx=1)` [docs/en/datasets/explorer/api.md:52-53]().
- **Image Search**: Provide an external image path or URL via `exp.get_similar(img="path/to/img.jpg")` to find matching samples within the dataset [docs/en/datasets/explorer/api.md:48-49]().

### 2. SQL Querying
Explorer supports standard SQL syntax to filter datasets based on metadata and labels. It can handle full `SELECT` statements or shorthand `WHERE` clauses (e.g., `WHERE labels LIKE '%person%'`) [docs/en/datasets/explorer/explorer.md:129-134](), [docs/en/datasets/explorer/api.md:169-171](), [docs/en/datasets/explorer/dashboard.md:70-74]().

### 3. Ask AI (Natural Language)
By integrating with Large Language Models (LLMs) like OpenAI, the Explorer can translate natural language prompts into executable SQL queries [docs/en/datasets/explorer/explorer.md:100-102](). Users can ask complex questions such as "show me 100 images with exactly one person and 2 dogs" [docs/en/datasets/explorer/api.md:145-148](), [docs/en/datasets/explorer/dashboard.md:58-60]().

**Natural Language to Code Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        [Prompt] --> "Show me 10 images with dogs"
    end

    subgraph "Code Entity Space"
        [AskAI] --> "Explorer.ask_ai()"
        [SQL] --> "Explorer.sql_query()"
        [Plot] --> "plot_query_result()"
    end

    [Prompt] --> [AskAI]
    [AskAI] -- "Generates SQL" --> [SQL]
    [SQL] -- "Returns pd.DataFrame" --> [Plot]
```
**Sources:** [docs/en/datasets/explorer/explorer.md:106-111](), [docs/en/datasets/explorer/api.md:145-148](), [docs/en/datasets/explorer/api.md:153-167](), [docs/en/datasets/explorer/dashboard.md:58-60]()

## Sub-Pages and Detailed Documentation

### [Explorer API and GUI](#13.1)
Detailed documentation on the `Explorer` class, its methods for embedding generation (`create_embeddings_table`), and the interactive Dash-based dashboard [docs/en/datasets/explorer/api.md:42-46](), [docs/en/datasets/explorer/dashboard.md:8-14](). This section covers the Pythonic interface for data scientists and the web-based GUI for non-technical exploration.
- **Key Symbols**: `Explorer`, `get_similar()`, `ask_ai()`, `sql_query()`, `plot_similar()`, `create_embeddings_table()`, `plot_query_result()`.
- **For details, see [Explorer API and GUI](#13.1)**.

### [Supported Datasets Reference](#13.2)
A comprehensive guide to the dataset formats and YAML configurations supported by the Explorer and wider YOLO ecosystem. It explains how the system handles different computer vision tasks, including detection, segmentation, pose, and OBB.
- **Key Concepts**: Dataset YAML schema, auto-downloading, path resolution, and task-specific formats like YOLO polygon, keypoint, and OBB formats [docs/en/datasets/detect/index.md:13-15](), [docs/en/datasets/segment/index.md:14-16](), [docs/en/datasets/pose/index.md:12-14](), [docs/en/datasets/obb/index.md:14-16]().
- **For details, see [Supported Datasets Reference](#13.2)**.

## Installation
To use the Explorer features (in supported versions), the optional `explorer` dependencies must be installed:
```bash
pip install ultralytics[explorer]
```
**Sources:** [docs/en/datasets/explorer/explorer.md:58-61](), [docs/en/datasets/explorer/api.md:29-35](), [docs/en/datasets/explorer/dashboard.md:33-35](), [docs/en/datasets/explorer/index.md:32-38]()

---

